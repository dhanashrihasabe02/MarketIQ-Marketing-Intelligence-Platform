import os
from datetime import datetime, timezone
from flask import Flask, render_template, redirect, url_for, request
from flask_login import current_user
from config import config
from app.extensions import db, login_manager, csrf, limiter


def create_app(config_name=None):
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config.get(config_name, config['default']))

    # Ensure uploads and instance directories exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.instance_path, exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)

    # Register blueprints
    from app.auth.routes import auth_bp
    from app.dashboard.routes import dashboard_bp
    from app.datasets.routes import datasets_bp
    from app.analytics.routes import analytics_bp
    from app.predictions.routes import predictions_bp
    from app.recommendations.routes import recommendations_bp
    from app.chatbot.routes import chatbot_bp
    from app.admin.routes import admin_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    app.register_blueprint(datasets_bp, url_prefix='/datasets')
    app.register_blueprint(analytics_bp, url_prefix='/analytics')
    app.register_blueprint(predictions_bp, url_prefix='/predictions')
    app.register_blueprint(recommendations_bp, url_prefix='/recommendations')
    app.register_blueprint(chatbot_bp, url_prefix='/chatbot')
    app.register_blueprint(admin_bp, url_prefix='/admin')

    # Root route: Landing page or Dashboard if already logged in
    @app.route('/')
    def index():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard.index'))
        return render_template('landing.html')

    # Security Headers
    @app.after_request
    def set_security_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        # CSP allowing Bootstrap 5, FontAwesome, Chart.js CDN assets
        response.headers['Content-Security-Policy'] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
            "font-src 'self' https://cdnjs.cloudflare.com; "
            "img-src 'self' data: https:; "
            "connect-src 'self';"
        )
        return response

    # Global template context processor
    @app.context_processor
    def inject_global_vars():
        active_dataset = None
        if current_user.is_authenticated:
            try:
                active_dataset = current_user.get_active_dataset()
            except Exception:
                active_dataset = None

        return {
            'app_name': 'MarketIQ',
            'current_year': datetime.now(timezone.utc).year,
            'active_dataset': active_dataset
        }

    # Custom Error Handlers
    @app.errorhandler(400)
    def bad_request(error):
        return render_template('errors/400.html'), 400

    @app.errorhandler(403)
    def forbidden(error):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(429)
    def ratelimit_handler(e):
        return render_template('errors/429.html', error=e), 429

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500

    return app
