from flask import Flask
from flask_cors import CORS
from config import Config
from database import init_db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app, resources={r"/api/*": {"origins": "*"}})

    init_db(app)

    from routes.captures import bp as captures_bp
    from routes.schemas import bp as schemas_bp
    from routes.test_cases import bp as test_cases_bp
    from routes.test_runs import bp as test_runs_bp
    from routes.dashboard import bp as dashboard_bp
    from routes.settings import bp as settings_bp

    app.register_blueprint(captures_bp)
    app.register_blueprint(schemas_bp)
    app.register_blueprint(test_cases_bp)
    app.register_blueprint(test_runs_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(settings_bp)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
