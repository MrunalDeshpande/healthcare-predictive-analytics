from flask import Blueprint, request, jsonify
from datetime import datetime
import bcrypt
import jwt
from config import Config
from database import db
from models import User
from utils.validators import validate_email, validate_password

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user account"""
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'message': 'No data provided'}), 400
    
    # Extract and validate fields
    username = data.get('username', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    full_name = data.get('full_name', '').strip()
    
    if not username or not email or not password:
        return jsonify({'success': False, 'message': 'Username, email, and password are required'}), 400
    
    if len(username) < 3:
        return jsonify({'success': False, 'message': 'Username must be at least 3 characters'}), 400
    
    if not validate_email(email):
        return jsonify({'success': False, 'message': 'Invalid email address format'}), 400
    
    valid, msg = validate_password(password)
    if not valid:
        return jsonify({'success': False, 'message': msg}), 400
    
    # Check for existing user
    if User.query.filter_by(username=username).first():
        return jsonify({'success': False, 'message': 'Username already taken'}), 409
    
    if User.query.filter_by(email=email).first():
        return jsonify({'success': False, 'message': 'Email already registered'}), 409
    
    # Hash password
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    # Create user
    user = User(
        username=username,
        email=email,
        password_hash=password_hash,
        full_name=full_name or username,
        created_at=datetime.utcnow()
    )
    
    db.session.add(user)
    db.session.commit()
    
    # Generate JWT
    token = jwt.encode(
        {'user_id': user.id, 'exp': datetime.utcnow() + Config.JWT_ACCESS_TOKEN_EXPIRES},
        Config.JWT_SECRET_KEY,
        algorithm='HS256'
    )
    
    return jsonify({
        'success': True,
        'message': 'Account created successfully',
        'token': token,
        'user': user.to_dict()
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    """Authenticate user and return JWT"""
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'message': 'No data provided'}), 400
    
    identifier = data.get('identifier', '').strip()  # username or email
    password = data.get('password', '')
    
    if not identifier or not password:
        return jsonify({'success': False, 'message': 'Username/email and password are required'}), 400
    
    # Find user by username or email
    user = User.query.filter(
        (User.username == identifier) | (User.email == identifier.lower())
    ).first()
    
    if not user:
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    
    # Verify password
    if not bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.session.commit()
    
    # Generate JWT
    token = jwt.encode(
        {'user_id': user.id, 'exp': datetime.utcnow() + Config.JWT_ACCESS_TOKEN_EXPIRES},
        Config.JWT_SECRET_KEY,
        algorithm='HS256'
    )
    
    return jsonify({
        'success': True,
        'message': 'Login successful',
        'token': token,
        'user': user.to_dict()
    }), 200


@auth_bp.route('/me', methods=['GET'])
def get_profile():
    """Get current user profile (requires auth)"""
    from utils.auth_middleware import token_required
    
    token = None
    auth_header = request.headers.get('Authorization')
    if auth_header and auth_header.startswith('Bearer '):
        token = auth_header.split(' ')[1]
    
    if not token:
        return jsonify({'success': False, 'message': 'Authentication required'}), 401
    
    try:
        payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
        user = User.query.get(payload['user_id'])
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        return jsonify({'success': True, 'user': user.to_dict()}), 200
    except jwt.ExpiredSignatureError:
        return jsonify({'success': False, 'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'success': False, 'message': 'Invalid token'}), 401


@auth_bp.route('/update', methods=['PUT'])
def update_profile():
    """Update user profile"""
    token = None
    auth_header = request.headers.get('Authorization')
    if auth_header and auth_header.startswith('Bearer '):
        token = auth_header.split(' ')[1]
    
    if not token:
        return jsonify({'success': False, 'message': 'Authentication required'}), 401
    
    try:
        payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
        user = User.query.get(payload['user_id'])
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return jsonify({'success': False, 'message': 'Invalid token'}), 401
    
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No data provided'}), 400
    
    # Update allowed fields
    if 'full_name' in data:
        user.full_name = data['full_name'].strip()
    if 'age' in data:
        user.age = data['age']
    if 'gender' in data:
        user.gender = data['gender']
    if 'phone' in data:
        user.phone = data['phone'].strip()
    if 'email' in data:
        new_email = data['email'].strip().lower()
        if not validate_email(new_email):
            return jsonify({'success': False, 'message': 'Invalid email format'}), 400
        existing = User.query.filter_by(email=new_email).first()
        if existing and existing.id != user.id:
            return jsonify({'success': False, 'message': 'Email already in use'}), 409
        user.email = new_email
    if 'theme' in data:
        user.theme = data['theme']
    if 'new_password' in data and data['new_password']:
        current_password = data.get('current_password', '')
        if not bcrypt.checkpw(current_password.encode('utf-8'), user.password_hash.encode('utf-8')):
            return jsonify({'success': False, 'message': 'Current password is incorrect'}), 400
        valid, msg = validate_password(data['new_password'])
        if not valid:
            return jsonify({'success': False, 'message': msg}), 400
        user.password_hash = bcrypt.hashpw(data['new_password'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    db.session.commit()
    return jsonify({'success': True, 'message': 'Profile updated successfully', 'user': user.to_dict()}), 200


@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """Simulate password reset (returns reset token for demo)"""
    data = request.get_json()
    email = data.get('email', '').strip().lower() if data else ''
    
    if not email:
        return jsonify({'success': False, 'message': 'Email is required'}), 400
    
    user = User.query.filter_by(email=email).first()
    
    # Always return success to prevent email enumeration
    if user:
        reset_token = jwt.encode(
            {'user_id': user.id, 'purpose': 'password_reset',
             'exp': datetime.utcnow() + __import__('datetime').timedelta(hours=1)},
            Config.JWT_SECRET_KEY,
            algorithm='HS256'
        )
        # In production, send reset_token via email
        return jsonify({
            'success': True,
            'message': 'If that email is registered, you will receive a reset link shortly.',
            'dev_token': reset_token  # Only for demo purposes
        }), 200
    
    return jsonify({
        'success': True,
        'message': 'If that email is registered, you will receive a reset link shortly.'
    }), 200
