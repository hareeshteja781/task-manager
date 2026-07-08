import os
from flask import Flask, redirect, render_template, url_for, session
from config import Config
from database import create_tables
from routes.auth_routes import auth_bp
from routes.task_routes import tasks_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)
    app.config["DB_READY"] = create_tables()

    @app.route("/")
    def index():
        if not app.config.get("DB_READY", False):
            return render_template("database_error.html")
        if "user_id" in session:
            return redirect(url_for("tasks.dashboard"))
        return redirect(url_for("auth.login"))

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def internal_server_error(error):
        return render_template("500.html"), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
