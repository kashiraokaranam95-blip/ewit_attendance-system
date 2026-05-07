from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import get_connection
from datetime import date

teacher_bp = Blueprint('teacher', __name__)

@teacher_bp.route('/teacher/dashboard')
def teacher_dashboard():
    if 'teacher_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
    SELECT s.id, s.subject_name,
           ROUND(
               IFNULL(
                   SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END) / NULLIF(COUNT(a.id), 0) * 100,
                   0
               ), 2
           ) AS attendance_percentage
    FROM subjects s
    LEFT JOIN attendance a ON a.subject_id = s.id
    WHERE s.teacher_id = %s
    GROUP BY s.id
    """, (session['teacher_id'],))
    subjects = cursor.fetchall()

    cursor.execute("""
    SELECT ROUND(
        IFNULL(
            SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END) / NULLIF(COUNT(a.id), 0) * 100,
            0
        ), 2
    ) AS overall_percentage
    FROM attendance a
    JOIN subjects s ON a.subject_id = s.id
    WHERE s.teacher_id = %s
    """, (session['teacher_id'],))
    overall = cursor.fetchone()

    cursor.execute("""
    SELECT COUNT(a.id) AS total_classes,
           SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END) AS total_present
    FROM attendance a
    JOIN subjects s ON a.subject_id = s.id
    WHERE s.teacher_id = %s
    """, (session['teacher_id'],))
    stats = cursor.fetchone()

    return render_template('teacher_dashboard.html', subjects=subjects, overall=overall, stats=stats)

@teacher_bp.route('/teacher/students', methods=['GET', 'POST'])
def manage_students():
    if 'teacher_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        student_id = request.form['student_id'].strip()
        name = request.form['name'].strip()
        password = request.form['password'].strip()

        if not student_id or not name or not password:
            flash('All fields are required.', 'danger')
        else:
            try:
                cursor.execute(
                    "INSERT INTO students (student_id, name, password) VALUES (%s, %s, %s)",
                    (student_id, name, password)
                )
                conn.commit()
                flash('Student added successfully.', 'success')
            except Exception as e:
                flash('Could not add student: ' + str(e), 'danger')

    cursor.execute("SELECT * FROM students ORDER BY student_id")
    students = cursor.fetchall()

    return render_template('teacher_students.html', students=students)

@teacher_bp.route('/teacher/subjects', methods=['GET', 'POST'])
def manage_subjects():
    if 'teacher_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        subject_name = request.form['subject_name'].strip()

        if not subject_name:
            flash('Subject name is required.', 'danger')
        else:
            try:
                cursor.execute(
                    "INSERT INTO subjects (subject_name, teacher_id) VALUES (%s, %s)",
                    (subject_name, session['teacher_id'])
                )
                conn.commit()
                flash('Subject added successfully.', 'success')
            except Exception as e:
                flash('Could not add subject: ' + str(e), 'danger')

    cursor.execute("SELECT * FROM subjects WHERE teacher_id=%s ORDER BY subject_name", (session['teacher_id'],))
    subjects = cursor.fetchall()

    return render_template('teacher_subjects.html', subjects=subjects)

@teacher_bp.route('/teacher/delete_subject/<int:subject_id>')
def delete_subject(subject_id):
    if 'teacher_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM attendance WHERE subject_id=%s", (subject_id,))
    cursor.execute("DELETE FROM subjects WHERE id=%s AND teacher_id=%s", (subject_id, session['teacher_id']))
    conn.commit()

    flash('Subject deleted successfully.', 'success')
    return redirect(url_for('teacher.manage_subjects'))

@teacher_bp.route('/teacher/delete_student/<int:student_id>')
def delete_student(student_id):
    if 'teacher_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM attendance WHERE student_id=%s", (student_id,))
    cursor.execute("DELETE FROM students WHERE id=%s", (student_id,))
    conn.commit()

    flash('Student deleted successfully.', 'success')
    return redirect(url_for('teacher.manage_students'))

@teacher_bp.route('/teacher/subject_report/<int:subject_id>')
def subject_report(subject_id):
    if 'teacher_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT subject_name FROM subjects WHERE id=%s AND teacher_id=%s",
        (subject_id, session['teacher_id'])
    )
    subject = cursor.fetchone()

    if not subject:
        flash('Subject not found.', 'danger')
        return redirect(url_for('teacher.teacher_dashboard'))

    cursor.execute("""
    SELECT st.id, st.student_id, st.name,
           SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END) AS presents,
           COUNT(a.id) AS total_classes,
           ROUND(
               IFNULL(
                   SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END) / NULLIF(COUNT(a.id), 0) * 100,
                   0
               ), 2
           ) AS percentage
    FROM students st
    LEFT JOIN attendance a ON a.student_id = st.id AND a.subject_id = %s
    GROUP BY st.id
    ORDER BY st.student_id
    """, (subject_id,))
    student_records = cursor.fetchall()

    cursor.execute("""
    SELECT ROUND(
        IFNULL(
            SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) / NULLIF(COUNT(id), 0) * 100,
            0
        ), 2
    ) AS subject_percentage
    FROM attendance
    WHERE subject_id=%s
    """, (subject_id,))
    subject_summary = cursor.fetchone()

    return render_template(
        'teacher_subject_report.html',
        subject=subject,
        student_records=student_records,
        subject_summary=subject_summary
    )

@teacher_bp.route('/mark_attendance/<int:subject_id>', methods=['GET', 'POST'])
def mark_attendance(subject_id):
    if 'teacher_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    cursor.execute("SELECT subject_name FROM subjects WHERE id=%s AND teacher_id=%s", (subject_id, session['teacher_id']))
    subject = cursor.fetchone()

    if request.method == 'POST':
        attendance_date = request.form['attendance_date']

        for student in students:
            status = request.form.get(f"status_{student['id']}")

            try:
                cursor.execute("""
                INSERT INTO attendance(student_id, subject_id, attendance_date, status)
                VALUES(%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE status=%s
                """, (
                    student['id'],
                    subject_id,
                    attendance_date,
                    status,
                    status
                ))
            except Exception as e:
                flash(str(e), 'danger')

        conn.commit()
        flash("Attendance saved successfully", "success")
        return redirect(url_for('teacher.teacher_dashboard'))

    return render_template('mark_attendance.html', students=students, subject=subject, today=date.today().isoformat())

@teacher_bp.route('/report')
def report():
    if 'teacher_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
    SELECT students.name, subjects.subject_name, attendance.attendance_date, attendance.status
    FROM attendance
    JOIN students ON attendance.student_id = students.id
    JOIN subjects ON attendance.subject_id = subjects.id
    ORDER BY attendance.attendance_date DESC
    """)

    records = cursor.fetchall()

    return render_template('report.html', records=records)
