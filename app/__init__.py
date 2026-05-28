import os

from flask import Flask

from config import Config
from app.datetime_utils import format_local_datetime, format_local_time
from app.extensions import csrf, db, migrate


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    if app.config.get("REQUIRE_STRICT_ENV"):
        database_url = os.getenv("DATABASE_URL", "").strip()
        secret_key = (app.config.get("SECRET_KEY") or "").strip()

        if not database_url:
            raise RuntimeError("DATABASE_URL es obligatoria en entorn de produccio.")
        if not secret_key or secret_key == "dev-secret-key":
            raise RuntimeError("SECRET_KEY valida i no per defecte es obligatoria en produccio.")

    csrf.init_app(app)
    db.init_app(app)
    migrate.init_app(app, db)

    @app.template_filter("local_datetime")
    def local_datetime_filter(value):
        return format_local_datetime(value, app.config["APP_TIMEZONE"])

    @app.template_filter("local_time")
    def local_time_filter(value):
        return format_local_time(value, app.config["APP_TIMEZONE"])

    from app import models  # noqa: F401
    from app.entry_registry.routes import entry_registry_bp
    from app.main.routes import main_bp
    from app.output_registry.routes import output_registry_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(entry_registry_bp)
    app.register_blueprint(output_registry_bp)

    return app
