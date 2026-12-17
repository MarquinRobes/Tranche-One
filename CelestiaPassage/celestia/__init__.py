"""Celestia Passage - Flask application factory."""
import logging
from pathlib import Path

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

from . import api, config, pages, security, seed
from .db import close_db, init_db
from .errors import AppError

BASE_DIR = Path(__file__).resolve().parent.parent


def create_app(overrides=None):
    app = Flask(__name__, template_folder=str(BASE_DIR / "templates"),
                static_folder=str(BASE_DIR / "static"), static_url_path="/static")
    app.config.update(config.default_config())
    app.config.update(overrides or {})
    if not app.config.get("SECRET_KEY"):
        app.config["SECRET_KEY"] = config.load_secret_key()
    # Keep dict key order: the front-end renders packages in the order the server sends them.
    app.json.sort_keys = False

    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    app.teardown_appcontext(close_db)
    init_db(app)
    seed.seed_if_empty(app)

    security.init_security(app)
    app.register_blueprint(api.bp)
    app.register_blueprint(pages.bp)
    _register_error_handlers(app)
    return app


def _wants_json():
    return request.path.startswith("/api/")


def _register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(exc):
        body = {"error": exc.message}
        if exc.field:
            body["field"] = exc.field
        return jsonify(body), exc.status

    @app.errorhandler(HTTPException)
    def handle_http_error(exc):
        if not _wants_json():
            return exc
        messages = {404: "Not found.", 405: "Method not allowed.", 413: "Request is too large.",
                    415: "Unsupported content type."}
        return jsonify({"error": messages.get(exc.code, exc.name)}), exc.code

    @app.errorhandler(Exception)
    def handle_unexpected(exc):
        app.logger.exception("Unhandled error: %s", exc)
        if _wants_json():
            return jsonify({"error": "Something went wrong on our side. Please try again."}), 500
        return "Internal Server Error", 500
