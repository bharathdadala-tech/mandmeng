import os
from datetime import datetime
import click
from flask import Flask, render_template, session
from flask_mail import Message
from config import config_map
from backend.extensions import db, mail, limiter
from backend.routes import main_bp, api_bp, admin_bp
from backend.models import SiteTranslation
from backend.services.i18n_service import get_translations
from backend.utils.security import get_csrf_token
from backend.utils.seed import seed_database


def create_app(config_name: str | None = None) -> Flask:
    env_name = config_name or os.environ.get("FLASK_ENV", "development")
    cfg = config_map.get(env_name, config_map["development"])

    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(cfg)

    if env_name == "production":
        secret = app.config.get("SECRET_KEY", "")
        if not secret or len(secret) < 32 or "replace-with" in secret or "dev-local" in secret:
            raise RuntimeError("Production requires a strong SECRET_KEY environment variable (at least 32 characters).")

    os.makedirs(app.config["RESUME_UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.config["PROJECT_UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    mail.init_app(app)
    limiter.init_app(app)

    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(admin_bp)

    @app.context_processor
    def inject_globals():
        lang = session.get("lang", "en")
        overrides = {}
        try:
            for row in SiteTranslation.query.all():
                overrides[row.key_name] = row.text_ar if lang == "ar" else row.text_en
        except Exception:
            pass
        t = get_translations(lang, overrides)
        return {
            "t": t,
            "lang": lang,
            "csrf_token": get_csrf_token,
            "current_year": datetime.now().year,
        }

    @app.after_request
    def apply_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        if not app.debug and not app.testing:
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return response

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template("errors/500.html"), 500

    @app.cli.command("init-db")
    def init_db_cmd():
        db.create_all()
        print("Database tables created.")

    @app.cli.command("seed-db")
    def seed_db_cmd():
        db.create_all()
        seed_database()
        print("Database seeded successfully.")

    @app.cli.command("test-email")
    @click.argument("recipient")
    def test_email_cmd(recipient):
        """Send a live SMTP verification email to RECIPIENT."""
        msg = Message(
            subject="M&M Engineering LLC — SMTP Verification Test",
            recipients=[recipient],
            body="Your Gmail SMTP configuration is working correctly.",
        )
        mail.send(msg)
        print(f"Test email sent successfully to {recipient}")

    return app


if __name__ == "__main__":
    application = create_app()
    with application.app_context():
        db.create_all()
        seed_database()
    application.run(host="0.0.0.0", port=5000)
