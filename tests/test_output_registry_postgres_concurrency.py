from concurrent.futures import ThreadPoolExecutor
import os

import pytest

from app import create_app
from app.extensions import db
from app.models import OutputRegistry
from config import TestingConfig


POSTGRES_TEST_DATABASE_URL = os.getenv("POSTGRES_TEST_DATABASE_URL")

pytestmark = pytest.mark.integration


class PostgresConcurrencyConfig(TestingConfig):
    SQLALCHEMY_DATABASE_URI = POSTGRES_TEST_DATABASE_URL or "postgresql+psycopg://invalid"


@pytest.fixture()
def postgres_app():
    if not POSTGRES_TEST_DATABASE_URL:
        pytest.skip("Defineix POSTGRES_TEST_DATABASE_URL per executar aquest test.")

    app = create_app(PostgresConcurrencyConfig)

    with app.app_context():
        if db.engine.dialect.name != "postgresql":
            pytest.skip("Aquest test nomes valida concurrencia real amb PostgreSQL.")
        db.drop_all()
        db.create_all()

    yield app

    with app.app_context():
        db.session.remove()
        db.drop_all()


def create_output_in_thread(app, index):
    with app.test_client() as client:
        response = client.post(
            "/registres/sortida/nou",
            data={"sender": f"Remitent {index}", "recipient": "Destinatari", "reason": "Concurrencia"},
            follow_redirects=True,
        )
        assert response.status_code == 200


def test_postgresql_assigns_unique_output_numbers_when_creating_concurrently(postgres_app):
    total_registries = 10

    with ThreadPoolExecutor(max_workers=total_registries) as executor:
        list(executor.map(lambda index: create_output_in_thread(postgres_app, index), range(total_registries)))

    with postgres_app.app_context():
        registries = OutputRegistry.query.order_by(OutputRegistry.number).all()

        assert len(registries) == total_registries
        assert [registry.number for registry in registries] == list(range(1, total_registries + 1))
        assert len({registry.registry_code for registry in registries}) == total_registries
