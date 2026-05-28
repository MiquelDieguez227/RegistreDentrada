import os

from app import create_app
from config import Config, ProductionConfig, TestingConfig


def _get_config_class_from_env():
    config_name = os.getenv("FLASK_CONFIG", "development").strip().lower()
    if config_name == "production":
        return ProductionConfig
    if config_name == "testing":
        return TestingConfig
    return Config


app = create_app(_get_config_class_from_env())


if __name__ == "__main__":
    app.run()
