from flask import Flask
from flask_cors import CORS
from routes.analyze import analyze_bp
from routes.reproduce import reproduce_bp
from routes.fix import fix_bp
from routes.history import history_bp
from routes.testgen import testgen_bp
from routes.models import models_bp
from database import init_db

app = Flask(__name__)
CORS(app)

# Register all API blueprints
app.register_blueprint(analyze_bp,   url_prefix="/api")
app.register_blueprint(reproduce_bp, url_prefix="/api")
app.register_blueprint(fix_bp,       url_prefix="/api")
app.register_blueprint(history_bp,   url_prefix="/api")
app.register_blueprint(testgen_bp,   url_prefix="/api")
app.register_blueprint(models_bp,    url_prefix="/api")

# Initialize database on startup
init_db()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
