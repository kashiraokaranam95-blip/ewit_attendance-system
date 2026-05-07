import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'attendance_secret_key')

    DB_CONFIG = {
        'host': os.environ.get('DB_HOST', 'localhost'),
        'user': os.environ.get('DB_USER', 'root'),
        'password': os.environ.get('DB_PASSWORD', 'password'),
        'database': os.environ.get('DB_NAME', 'attendance_system')
    }
