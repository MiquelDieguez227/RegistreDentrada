from datetime import date

from app.extensions import db
from app.models import EntryRegistry, EntryRegistryCounter


def test_home_and_registry_pages_load(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Registre Entrada" in response.data

    response = client.get("/registres/entrada")
    assert response.status_code == 200
    assert b"Registres d'entrada" in response.data


def test_create_entry_assigns_sequential_registry_numbers(client, app):
    year = date.today().year % 100

    first_response = client.post(
        "/registres/entrada/nou",
        data={"sender": "Ajuntament", "reason": "Primera entrada"},
        follow_redirects=True,
    )
    second_response = client.post(
        "/registres/entrada/nou",
        data={"sender": "Consell", "reason": "Segona entrada"},
        follow_redirects=True,
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    with app.app_context():
        entries = EntryRegistry.query.order_by(EntryRegistry.number).all()
        counter = db.session.get(EntryRegistryCounter, year)

        assert [entry.registry_code for entry in entries] == [f"1/{year:02d}", f"2/{year:02d}"]
        assert counter.current_number == 2


def test_new_entry_form_previews_next_number_and_today(client, app):
    year = date.today().year % 100
    today = date.today().strftime("%d/%m/%Y")

    client.post(
        "/registres/entrada/nou",
        data={"sender": "Ajuntament", "reason": "Primera entrada"},
    )

    response = client.get("/registres/entrada/nou")

    assert response.status_code == 200
    assert f"2/{year:02d}".encode() in response.data
    assert today.encode() in response.data
    assert b"readonly" in response.data


def test_edit_entry_keeps_registry_number_and_date(client, app):
    year = date.today().year % 100

    client.post(
        "/registres/entrada/nou",
        data={"sender": "Ajuntament", "reason": "Motiu original"},
    )

    with app.app_context():
        entry = EntryRegistry.query.one()
        entry_id = entry.id
        original_code = entry.registry_code
        original_date = entry.date

    response = client.post(
        f"/registres/entrada/{entry_id}/editar",
        data={"sender": "Ajuntament editat", "reason": "Motiu editat"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert f"1/{year:02d}".encode() in response.data

    with app.app_context():
        entry = db.session.get(EntryRegistry, entry_id)

        assert entry.registry_code == original_code
        assert entry.date == original_date
        assert entry.sender == "Ajuntament editat"
        assert entry.reason == "Motiu editat"


def test_delete_entry_removes_registry(client, app):
    client.post(
        "/registres/entrada/nou",
        data={"sender": "Ajuntament", "reason": "Motiu"},
    )

    with app.app_context():
        entry_id = EntryRegistry.query.one().id

    response = client.post(
        f"/registres/entrada/{entry_id}/eliminar",
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"eliminat correctament" in response.data

    with app.app_context():
        assert EntryRegistry.query.count() == 0
