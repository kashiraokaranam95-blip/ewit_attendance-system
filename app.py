from flask import Flask, redirect, url_for
from config import Config
from routes.auth import auth_bp
from routes.teacher import teacher_bp
from routes.student import student_bp

app = Flask(__name__)
app.config.from_object(Config)

app.register_blueprint(auth_bp)
app.register_blueprint(teacher_bp)
app.register_blueprint(student_bp)

@app.route('/')
def home():
    return redirect(url_for('auth.login'))

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
