import os
from flask import Flask, jsonify
from dotenv import load_dotenv
from .database import db
from .routes import categories_bp, items_bp

load_dotenv()


def create_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ["DATABASE_URL"]
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    app.url_map.strict_slashes = False

    app.register_blueprint(categories_bp)
    app.register_blueprint(items_bp)

    with app.app_context():
        db.create_all()

    @app.errorhandler(400)
    def bad_request(e):
        return jsonify(error=str(e.description)), 400

    @app.errorhandler(404)
    def not_found(e):
        return jsonify(error=str(e.description)), 404

    @app.errorhandler(409)
    def conflict(e):
        return jsonify(error=str(e.description)), 409

    return app
