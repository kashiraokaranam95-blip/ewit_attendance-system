from flask import Blueprint, render_template, session, redirect, url_for
from models import get_connection

student_bp = Blueprint('student', __name__)

@student_bp.route('/student/dashboard')
def student_dashboard():
    if 'student_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
    SELECT s.subject_name,
           SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END) AS presents,
           COUNT(a.id) AS total_classes,
           ROUND(
               (SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END) / COUNT(a.id)) * 100,
               2
           ) AS percentage
    FROM attendance a
    JOIN subjects s ON a.subject_id = s.id
    WHERE a.student_id = %s
    GROUP BY s.subject_name
    """

    cursor.execute(query, (session['student_id'],))
    records = cursor.fetchall()

    overall_query = """
    SELECT ROUND(
        (SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) / COUNT(id)) * 100,
        2
    ) AS overall_percentage
    FROM attendance
    WHERE student_id=%s
    """

    cursor.execute(overall_query, (session['student_id'],))
    overall = cursor.fetchone()

    return render_template(
        'student_dashboard.html',
        records=records,
        overall=overall
    )
