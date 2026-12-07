import bcrypt
from flask import jsonify
from flask_jwt_extended import create_access_token, get_jwt_identity
from app.models import User, db

def hash_password(password):
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def check_password(password, password_hash):
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))

def register_user(username, email, password):
    if User.query.filter_by(username=username).first():
        return None, "Username already exists"
    if User.query.filter_by(email=email).first():
        return None, "Email already exists"

    user = User(
        username=username,
        email=email,
        password_hash=hash_password(password)
    )
    db.session.add(user)
    db.session.commit()

    return user, None

def login_user(email, password):
    user = User.query.filter_by(email=email).first()
    if not user or not check_password(password, user.password_hash):
        return None, "Invalid credentials"

    access_token = create_access_token(identity=str(user.id))
    return user, access_token

def get_current_user():
    user_id = get_jwt_identity()
    return User.query.get(user_id)