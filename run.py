"""LabVirtuoso — Application Entry Point"""
import os
from app import create_app

# BUG FIX: FLASK_ENV is deprecated in Flask 3.x. Use APP_ENV instead.
# Falls back to 'default' (DevelopmentConfig) if not set or unrecognised.
config_name = os.environ.get('APP_ENV') or os.environ.get('FLASK_ENV') or 'default'

app = create_app(config_name)

if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 5000)),
        debug=app.config.get('DEBUG', True)
    )
