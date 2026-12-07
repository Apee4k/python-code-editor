from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.auth import register_user, login_user, get_current_user
from app.models import User, CodeRun, db
from sqlalchemy import func

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not all([username, email, password]):
        return jsonify({'error': 'Missing required fields'}), 400

    user, error = register_user(username, email, password)
    if error:
        return jsonify({'error': error}), 400

    return jsonify({'message': 'User created successfully', 'user': user.to_dict()}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    email = data.get('email')
    password = data.get('password')

    if not all([email, password]):
        return jsonify({'error': 'Missing email or password'}), 400

    user, access_token = login_user(email, password)
    if not user:
        return jsonify({'error': 'Invalid credentials'}), 401

    return jsonify({
        'access_token': access_token,
        'user': user.to_dict()
    }), 200

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_me():
    user = get_current_user()
    if not user:
        return jsonify({'error': 'User not found'}), 404

    return jsonify(user.to_dict()), 200

@auth_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_stats():
    user = get_current_user()
    if not user:
        return jsonify({'error': 'User not found'}), 404

    # Считаем общее количество запусков кода
    total_runs = CodeRun.query.filter_by(user_id=user.id).count()
    
    # Считаем количество УНИКАЛЬНЫХ решенных задач
    # (если пользователь решил одну задачу 5 раз, считаем как 1)
    solved_tasks = db.session.query(func.count(func.distinct(CodeRun.task_id))).filter(
        CodeRun.user_id == user.id,
        CodeRun.is_successful == True,
        CodeRun.task_id != None
    ).scalar()

    return jsonify({
        'total_runs': total_runs,
        'solved_tasks': solved_tasks
    }), 200