
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

from config import Config


# Initialise database
db = SQLAlchemy()

# Initialise login manager
login_manager = LoginManager()


def create_app(test_config=None):
    app = Flask(__name__)

    # Load application configuration
    app.config.from_object(Config)

    # Apply test configuration when provided
    if test_config:
        app.config.update(test_config)

    # Initialise extensions
    db.init_app(app)

    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."

    # Register blueprints
    from routes.auth_routes import auth_bp
    from routes.customer_routes import customer_bp
    from routes.admin_routes import admin_bp
    from routes.vehicle_routes import vehicle_bp
    from routes.booking_routes import booking_bp
    from routes.rental_routes import rental_bp
    from routes.payment_routes import payment_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(customer_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(vehicle_bp)
    app.register_blueprint(booking_bp)
    app.register_blueprint(rental_bp)
    app.register_blueprint(payment_bp)

    # Homepage
    @app.route("/")
    def index():
        return render_template("index.html")

    # Error pages
    @app.errorhandler(403)
    def forbidden(error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_server_error(error):
        return render_template("errors/500.html"), 500

    # Load database models and create tables
    with app.app_context():
        import models
        db.create_all()

    return app


# Load user for Flask-Login
@login_manager.user_loader
def load_user(user_id):
    from models.user import User

    try:
        return db.session.get(User, int(user_id))
    except (TypeError, ValueError):
        return None


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True)
