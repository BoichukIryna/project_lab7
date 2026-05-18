from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
import os

# Ініціалізуємо розширення БЕЗ app
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'          # куди редіректити незалогінених
login_manager.login_message = 'Будь ласка, увійдіть для доступу до цієї сторінки.'
login_manager.login_message_category = 'warning'


def create_app():
    """Application Factory — функція що створює і налаштовує app"""
    app = Flask(__name__, template_folder='templates')

    # Завантажуємо конфіг з класу
    env = os.environ.get('FLASK_ENV') or 'config.DevelopmentConfig'
    app.config.from_object(env)

    # Підключаємо розширення до app
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Реєструємо Blueprint-и (ескізи)
    from .views import main_bp
    from .auth import auth_bp
    from .admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')

    return app
