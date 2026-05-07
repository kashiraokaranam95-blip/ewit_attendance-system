from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import get_connection

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user_type = request.form['user_type']
        user_id = request.form['user_id']
        password = request.form['password']

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        if user_type == 'student':
            cursor.execute("SELECT * FROM students WHERE student_id=%s AND password=%s", (user_id, password))
            user = cursor.fetchone()

            if user:
                session['student_id'] = user['id']
                session['student_name'] = user['name']
                return redirect(url_for('student.student_dashboard'))

        elif user_type == 'teacher':
            cursor.execute("SELECT * FROM teachers WHERE teacher_id=%s AND password=%s", (user_id, password))
            user = cursor.fetchone()

            if user:
                session['teacher_id'] = user['id']
                session['teacher_name'] = user['name']
                return redirect(url_for('teacher.teacher_dashboard'))

        flash("Invalid Credentials", "danger")

    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully", "success")
    return redirect(url_for('auth.login'))
