"""
Gate Pass Management System — Flask App Factory
"""
import os
from flask import Flask
from flask_session import Session
from flask_wtf.csrf import CSRFProtect
import firebase_admin
from firebase_admin import credentials, firestore

db = None
csrf = CSRFProtect()


def create_app():
    """Application factory pattern."""
    global db

    app = Flask(
        __name__,
        template_folder=os.path.join(os.path.dirname(os.path.dirname(__file__)), 'templates'),
        static_folder=os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static'),
    )

    # --- Core Config ---
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'change-this-in-production-use-a-random-key')
    app.config['SESSION_PERMANENT'] = False
    app.config['SESSION_TYPE'] = 'filesystem'
    app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'photos')
    app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024  # 2 MB upload limit

    # --- Extensions ---
    Session(app)
    csrf.init_app(app)

    # --- Firebase ---
    if not firebase_admin._apps:
        config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'firebase_config.json')
        cred = credentials.Certificate(config_path)
        firebase_admin.initialize_app(cred)
    db = firestore.client()

    # --- Cache headers ---
    @app.after_request
    def add_cache_control(response):
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response

    # --- Register Blueprints ---
    from app.routes.auth_routes import auth_bp
    from app.routes.student_routes import student_bp
    from app.routes.faculty_routes import faculty_bp
    from app.routes.hod_routes import hod_bp
    from app.routes.security_routes import security_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp, url_prefix='/student')
    app.register_blueprint(faculty_bp, url_prefix='/faculty')
    app.register_blueprint(hod_bp, url_prefix='/hod')
    app.register_blueprint(security_bp, url_prefix='/security')

    # --- Health check ---
    @app.route('/health')
    def health_check():
        from datetime import datetime
        from flask import jsonify
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'service': 'Gate Pass Management System'
        }), 200

    return app
