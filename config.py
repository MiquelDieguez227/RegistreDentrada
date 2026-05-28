import os

from dotenv import load_dotenv


load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    APP_TIMEZONE = os.getenv("APP_TIMEZONE", "Europe/Madrid")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://registre:registre@localhost:5432/registre_entrada",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    REQUIRE_STRICT_ENV = False


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    REQUIRE_STRICT_ENV = True
