"""Flask extensions — initialized here to avoid circular imports.

NOTE: Flask-PyMongo 2.3.0 is incompatible with Flask 3.x (requires Flask < 2.3).
      Replaced with direct PyMongo integration using Flask's app context (g).
"""
from flask import g, current_app
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_wtf.csrf import CSRFProtect
from pymongo import MongoClient

bcrypt = Bcrypt()
login_manager = LoginManager()
cors = CORS()
limiter = Limiter(key_func=get_remote_address)
csrf = CSRFProtect()

login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'warning'


# ---------------------------------------------------------------------------
# PyMongo direct integration — replaces Flask-PyMongo
# ---------------------------------------------------------------------------

class _DB:
    """Thin proxy so existing code using mongo.db.collection still works."""

    @property
    def db(self):
        if 'mongo_db' not in g:
            client = current_app.extensions['pymongo_client']
            g.mongo_db = client.get_database()
        return g.mongo_db


mongo = _DB()


def init_pymongo(app):
    """Call from create_app() instead of mongo.init_app(app)."""
    uri = app.config.get('MONGO_URI', 'mongodb://localhost:27017/labvirtuoso')
    # Derive DB name from URI (last path segment) or default
    from urllib.parse import urlparse
    parsed = urlparse(uri)
    db_name = parsed.path.lstrip('/') or 'labvirtuoso'
    client = MongoClient(uri)
    # Store DB name on client so _DB.db can retrieve it
    client._labvirtuoso_db_name = db_name
    app.extensions['pymongo_client'] = client
    app.extensions['pymongo_db_name'] = db_name

    # Patch _DB to use db_name from config
    original_db = _DB.db.fget

    def db_getter(self):
        if 'mongo_db' not in g:
            c = current_app.extensions['pymongo_client']
            db_n = current_app.extensions['pymongo_db_name']
            g.mongo_db = c[db_n]
        return g.mongo_db

    _DB.db = property(db_getter)
