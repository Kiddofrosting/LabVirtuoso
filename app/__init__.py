"""
LabVirtuoso - Kenya Curriculum Virtual Laboratory Platform
Application Factory
"""
from flask import Flask
from app.config import config
from app.extensions import bcrypt, login_manager, cors, limiter, csrf, init_pymongo


def create_app(config_name=None):
    # BUG FIX: FLASK_ENV is deprecated in Flask 3.x and its value may not map
    # to our config dict. Use FLASK_DEBUG / explicit APP_ENV instead, and fall
    # back gracefully so an unknown value never raises a KeyError.
    if config_name is None or config_name not in config:
        config_name = 'default'

    app = Flask(__name__, static_folder='../static', template_folder='templates')
    app.config.from_object(config[config_name])

    # Initialize extensions
    # BUG FIX: Flask-PyMongo 2.3.0 is incompatible with Flask 3.x.
    #          Replaced with direct PyMongo via init_pymongo().
    init_pymongo(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    cors.init_app(app)
    limiter.init_app(app)
    csrf.init_app(app)

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.experiments import experiments_bp
    from app.routes.simulations import simulations_bp
    from app.routes.analytics import analytics_bp
    from app.errors.handlers import errors_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(experiments_bp)
    app.register_blueprint(simulations_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(errors_bp)

    # User loader
    from app.models.user import User
    from bson.objectid import ObjectId

    @login_manager.user_loader
    def load_user(user_id):
        try:
            user_doc = mongo_db_loader(app, user_id)
            return User(user_doc) if user_doc else None
        except Exception:
            return None

    def mongo_db_loader(app, user_id):
        from app.extensions import mongo
        return mongo.db.users.find_one({'_id': ObjectId(user_id)})

    return app
