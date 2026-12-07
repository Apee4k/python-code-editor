from app import db
from datetime import datetime

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    code_runs = db.relationship('CodeRun', backref='user', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'is_admin': self.is_admin,
            'created_at': self.created_at.isoformat()
        }

class CodeRun(db.Model):
    __tablename__ = 'code_runs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=True)
    is_successful = db.Column(db.Boolean, default=False)
    code = db.Column(db.Text, nullable=False)
    output = db.Column(db.Text)
    error = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'output': self.output,
            'error': self.error,
            'created_at': self.created_at.isoformat()
        }

class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    initial_code = db.Column(db.Text, default='# Write your code here\n')
    test_cases = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'initial_code': self.initial_code,
            'test_cases': self.test_cases 
        }

class CodeSession(db.Model):
    __tablename__ = 'code_sessions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=True)
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    time_spent_seconds = db.Column(db.Float, default=0.0)
    
    # Финальный код, который был отправлен
    final_code = db.Column(db.Text, nullable=False)
    
    # Самые важные метрики (для быстрой фильтрации)
    paste_count = db.Column(db.Integer, default=0)
    delete_count = db.Column(db.Integer, default=0)
    
    # Полный лог событий (сырые данные для обучения)
    # Здесь мы сохраним всё: нажатия, паузы, движения курсора
    events_log = db.Column(db.JSON, nullable=False) 