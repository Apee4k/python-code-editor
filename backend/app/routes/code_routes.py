from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.auth import get_current_user
from app.code_executor import execute_python_code
from app.models import db, CodeRun, Task
import json

code_bp = Blueprint('code', __name__)

@code_bp.route('/execute', methods=['POST'])
@jwt_required()
def execute_code():
    user = get_current_user()
    if not user:
        return jsonify({'error': 'User not found'}), 401

    data = request.get_json()
    code = data.get('code', '')
    task_id = data.get('task_id')

    if not code:
        return jsonify({'error': 'No code provided'}), 400

    if len(code) > 10000:
        return jsonify({'error': 'Code too long (max 10000 characters)'}), 400

    test_cases = None
    
    # Если передан task_id, ищем задачу в базе и достаем тесты
    if task_id:
        # Используем новый метод SQLAlchemy 2.0
        task = db.session.get(Task, task_id)
        
        if task and task.test_cases:
            try:
                # Превращаем JSON-строку из базы в список
                test_cases = json.loads(task.test_cases)
                # Отладочный вывод в логи
                print(f"DEBUG: Загружены тесты для задачи {task_id}: {test_cases}")
            except Exception as e:
                print(f"DEBUG: Ошибка парсинга тестов: {e}")

    # Выполняем код (с тестами или без)
    result = execute_python_code(code, test_cases=test_cases)

    is_successful = False
    if test_cases and result.get('tests'):
        is_successful = all(test.get('passed') for test in result['tests'])

    # Сохраняем в историю
    code_run = CodeRun(
        user_id=user.id,
        task_id=task_id, 
        is_successful=is_successful,
        code=code, 
        output=json.dumps(result.get('tests', [])) if test_cases else result.get('output', ''), 
        error=result.get('error')
    )
    db.session.add(code_run)
    db.session.commit()

    return jsonify(result), 200

@code_bp.route('/history', methods=['GET'])
@jwt_required()
def get_history():
    user = get_current_user()
    if not user:
        return jsonify({'error': 'User not found'}), 401

    runs = CodeRun.query.filter_by(user_id=user.id).order_by(CodeRun.created_at.desc()).limit(50).all()
    return jsonify([run.to_dict() for run in runs]), 200