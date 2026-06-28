from functools import wraps
from flask import request, jsonify
import jwt
from datetime import datetime
from config import Config


def token_required(f):
    """JWT token authentication decorator"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Extract token from Authorization header (Bearer scheme)
        auth_header = request.headers.get('Authorization')
        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
        
        if not token:
            return jsonify({'success': False, 'message': 'Authentication token is required'}), 401
        
        try:
            # Decode JWT
            payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            current_user_id = payload['user_id']
        except jwt.ExpiredSignatureError:
            return jsonify({'success': False, 'message': 'Token has expired. Please login again.'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'success': False, 'message': 'Invalid token. Please login again.'}), 401
        
        # Import here to avoid circular imports
        from models import User
        current_user = User.query.get(current_user_id)
        if not current_user:
            return jsonify({'success': False, 'message': 'User not found'}), 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated
