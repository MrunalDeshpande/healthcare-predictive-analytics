"""
Healthcare Predictive Analytics - Flask Backend Application

Main entry point for the Flask API server.
Handles CORS, JWT auth, database initialization, and route registration.
"""

from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from database import init_db


def create_app():
    """Create and configure the Flask application"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Enable CORS for all routes (allow frontend origin)
    CORS(app, resources={
        r"/api/*": {
            "origins": Config.CORS_ORIGINS,
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    # Initialize database
    init_db(app)
    
    # Import and register blueprints
    from routes.auth import auth_bp
    from routes.predict import predict_bp
    from routes.analytics import analytics_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(predict_bp, url_prefix='/api/predict')
    app.register_blueprint(analytics_bp, url_prefix='/api')
    
    # Health check endpoint
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """API health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'service': 'Healthcare Analytics API',
            'version': '1.0.0'
        }), 200
    
    # Global error handlers
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({'success': False, 'message': 'Endpoint not found'}), 404
    
    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({'success': False, 'message': 'Method not allowed'}), 405
    
    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({'success': False, 'message': 'Internal server error'}), 500
    
    return app


if __name__ == '__main__':
    app = create_app()
    print("Healthcare Analytics API Server starting...")
    print("API available at: http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
