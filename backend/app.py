"""Flask application entry point for the Oshrat AI Cakes backend."""
from flask import Flask, jsonify
from flask_cors import CORS

from config import Config
from routes.chat import chat_bp
from routes.designs import designs_bp
from routes.pricing import pricing_bp
from routes.orders import orders_bp
from routes.gallery import gallery_bp
from routes.admin import admin_bp


def create_app():
    flask_app = Flask(__name__)
    flask_app.config["SECRET_KEY"] = Config.SECRET_KEY

    CORS(
        flask_app,
        origins=Config.cors_origins(),
        supports_credentials=True,
        allow_headers=["Content-Type", "Authorization"],
    )

    flask_app.register_blueprint(chat_bp, url_prefix="/api")
    flask_app.register_blueprint(designs_bp, url_prefix="/api")
    flask_app.register_blueprint(pricing_bp, url_prefix="/api")
    flask_app.register_blueprint(orders_bp, url_prefix="/api")
    flask_app.register_blueprint(gallery_bp, url_prefix="/api")
    flask_app.register_blueprint(admin_bp, url_prefix="/api/admin")

    @flask_app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    @flask_app.errorhandler(404)
    def not_found(_error):
        return jsonify({"success": False, "error": "Not found"}), 404

    @flask_app.errorhandler(500)
    def server_error(_error):
        return jsonify({"success": False, "error": "Internal server error"}), 500

    return flask_app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=Config.APP_ENV == "local")
