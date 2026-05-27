from flask import Flask

from config import Config
from app.extensions import csrf, db, migrate


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    csrf.init_app(app)
    db.init_app(app)
    migrate.init_app(app, db)

    from app import models  # noqa: F401
    from app.entry_registry.routes import entry_registry_bp
    from app.main.routes import main_bp
    from app.output_registry.routes import output_registry_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(entry_registry_bp)
    app.register_blueprint(output_registry_bp)

    return app
