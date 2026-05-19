import os
from flask import Flask, send_from_directory, send_file
from flask_cors import CORS
from dotenv import load_dotenv
from database import init_db
from routes.auth import auth_bp
from routes.public import public_bp
from routes.admin import admin_bp
from routes.crawler import crawler_bp
from routes.search import search_bp
from routes.crawler_enhanced import crawler_bp_enhanced

# Load environment variables
load_dotenv()

def create_app():
    """Create and configure Flask app"""
    app = Flask(__name__)
    
    # Enable CORS
    CORS(app)
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(crawler_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(crawler_bp_enhanced)
    
    # Health check
    @app.route('/health', methods=['GET'])
    def health():
        return {'ok': True}, 200
    
    # Serve static files (frontend)
    frontend_path = os.path.join(os.path.dirname(__file__), '..', 'frontend')
    
    @app.route('/', methods=['GET'])
    def serve_index():
        return send_from_directory(frontend_path, 'index.html')
    
    @app.route('/login.html', methods=['GET'])
    def serve_login():
        return send_from_directory(frontend_path, 'login.html')
    
    @app.route('/admin.html', methods=['GET'])
    def serve_admin():
        return send_from_directory(frontend_path, 'admin.html')
    
    @app.route('/assets/<path:path>', methods=['GET'])
    def serve_assets(path):
        return send_from_directory(os.path.join(frontend_path, 'assets'), path)
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        # Serve index.html for client-side routing
        if not e.path.startswith('/api'):
            return send_from_directory(frontend_path, 'index.html')
        return {'error': 'Not found'}, 404
    
    @app.errorhandler(500)
    def internal_error(e):
        return {'error': 'Internal server error'}, 500
    
    return app

def main():
    """Initialize database and start server"""
    try:
        print('Initializing database...')
        init_db()
        
        app = create_app()
        
        port = int(os.getenv('PORT', 4000))
        print(f'\n✓ API listening on http://localhost:{port}')
        print('✓ Backend is ready!')
        
        app.run(host='localhost', port=port, debug=False)
    
    except Exception as e:
        print(f'Fatal error: {e}')
        exit(1)

if __name__ == '__main__':
    main()
