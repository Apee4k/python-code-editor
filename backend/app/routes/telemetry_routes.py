from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.auth import get_current_user
from app.models import db, CodeSession

telemetry_bp = Blueprint('telemetry', __name__)

@telemetry_bp.route('/save', methods=['POST'])
@jwt_required()
def save_session():
    user = get_current_user()
    if not user:
        return jsonify({'error': 'User not found'}), 401

    data = request.get_json()
    
    # Считаем базовые метрики из лога
    events = data.get('events', [])
    paste_count = sum(1 for e in events if e.get('type') == 'paste')
    delete_count = sum(1 for e in events if e.get('type') == 'delete')
    
    session = CodeSession(
        user_id=user.id,
        task_id=data.get('task_id'),
        time_spent_seconds=data.get('time_spent_seconds', 0),
        final_code=data.get('final_code', ''),
        paste_count=paste_count,
        delete_count=delete_count,
        events_log=events
    )
    
    db.session.add(session)
    db.session.commit()

    return jsonify({'status': 'ok', 'session_id': session.id}), 201