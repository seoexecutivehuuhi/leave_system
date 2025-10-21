import os
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'change-this-secret')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL',
        'sqlite:///' + os.path.join(basedir, 'leave_system.db'))
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    REMEMBER_COOKIE_DURATION = timedelta(days=7)

    # --- SMTP / Email Settings ---
    MAIL_SERVER = 'smtp.gmail.com'          # SMTP server (Gmail)
    MAIL_PORT = 587                         # Port for TLS
    MAIL_USE_TLS = True
    MAIL_USE_SSL = False
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', 'shizankhan0@gmail.com')   # your Gmail
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', 'dxqtytmqsenilspo')     # Gmail app password
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', 'shizankhan0@gmail.com')
