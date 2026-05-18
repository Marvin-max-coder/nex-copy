from flask import Blueprint, request, jsonify
from database import get, run
from routes.auth_utils import verify_password, create_token

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/auth/login', methods=['POST'])
def login():
    """Login endpoint"""
    try:
        data = request.get_json() or {}
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': 'Username and password required'}), 400
        
        user = get('SELECT * FROM users WHERE username = ?', [username])
        if not user:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        if not verify_password(password, user['passwordHash']):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        token = create_token(user['id'], user['username'], user['role'])
        return jsonify({
            'token': token,
            'role': user['role'],
            'username': user['username']
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
