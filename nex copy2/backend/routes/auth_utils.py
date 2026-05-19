import jwt
import bcrypt
from functools import wraps
from flask import request, jsonify
import os

JWT_SECRET = os.getenv('JWT_SECRET', 'your_secret_key_here')

def hash_password(password):
    """Hash a password"""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def verify_password(password, password_hash):
    """Verify a password"""
    return bcrypt.checkpw(password.encode(), password_hash.encode())

def create_token(user_id, username, role):
    """Create JWT token"""
    return jwt.encode({
        'id': str(user_id),
        'username': username,
        'role': role
    }, JWT_SECRET, algorithm='HS256')

def require_auth(f):
    """Require authentication middleware"""
    @wraps(f)
    def decorated(*args, **kwargs):
        header = request.headers.get('Authorization', '')
        token = header.replace('Bearer ', '') if header.startswith('Bearer ') else None
        
        if not token:
            return jsonify({'error': 'Missing Bearer token'}), 401
        
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
            request.user = payload
            return f(*args, **kwargs)
        except:
            return jsonify({'error': 'Invalid token'}), 401
    
    return decorated

def require_role(role):
    """Require specific role"""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not hasattr(request, 'user'):
                return jsonify({'error': 'Not authenticated'}), 401
            if request.user.get('role') != role:
                return jsonify({'error': 'Forbidden'}), 403
            return f(*args, **kwargs)
        return decorated
    return decorator
