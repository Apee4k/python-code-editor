from flask import Blueprint, jsonify, request
from app.models import Task, db
from app.auth import get_current_user
from flask_jwt_extended import jwt_required

task_bp = Blueprint('tasks', __name__)

@task_bp.route('/', methods=['GET'])
def get_tasks():
    tasks = Task.query.all()
    return jsonify([task.to_dict() for task in tasks]), 200

@task_bp.route('/<int:task_id>', methods=['GET'])
def get_task(task_id):
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    return jsonify(task.to_dict()), 200


@task_bp.route('/', methods=['POST'])
@jwt_required()
def create_task():
    user = get_current_user()
    if not user or not user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json()
    title = data.get('title')
    description = data.get('description')
    initial_code = data.get('initial_code', '# Write your code here\n')

    if not title or not description:
        return jsonify({'error': 'Title and description are required'}), 400

    new_task = Task(title=title, description=description, initial_code=initial_code, test_cases=data.get('test_cases', '[]'))
    db.session.add(new_task)
    db.session.commit()

    return jsonify(new_task.to_dict()), 201


@task_bp.route('/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    user = get_current_user()
    if not user or not user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403

    task = Task.query.get(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404

    data = request.get_json()
    task.title = data.get('title', task.title)
    task.description = data.get('description', task.description)
    task.initial_code = data.get('initial_code', task.initial_code)
    task.test_cases = data.get('test_cases', task.test_cases)

    db.session.commit()
    return jsonify(task.to_dict()), 200

@task_bp.route('/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    user = get_current_user()
    if not user or not user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403

    task = Task.query.get(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404

    db.session.delete(task)
    db.session.commit()
    return jsonify({'message': 'Task deleted'}), 200