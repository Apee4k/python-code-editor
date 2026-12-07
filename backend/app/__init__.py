from flask import Flask
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from datetime import timedelta
import os

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)

    # Конфигурация
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
    app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'dev-jwt-secret')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

    # Инициализация расширений
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    CORS(app, origins=['http://localhost', 'http://localhost:80'])

    # Регистрация маршрутов
    from app.routes.auth_routes import auth_bp
    from app.routes.code_routes import code_bp
    from app.routes.task_routes import task_bp
    from app.routes.telemetry_routes import telemetry_bp
    app.register_blueprint(telemetry_bp, url_prefix='/api/telemetry')
    app.register_blueprint(task_bp, url_prefix='/api/tasks')

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(code_bp, url_prefix='/api/code')

    @app.route('/health')
    def health():
        return {'status': 'ok'}, 200

    return app