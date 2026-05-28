from datetime import date, timedelta
from io import BytesIO

from openpyxl import load_workbook

from app.datetime_utils import local_today
from app.entry_registry import routes as entry_registry_routes
from app.extensions import db
from app.models import EntryRegistry, EntryRegistryCounter


def create_entry(client, sender="Ajuntament", reason="Motiu"):
    return client.post(
        "/registres/entrada/nou",
        data={"sender": sender, "reason": reason},
        follow_redirects=True,
    )


def test_home_and_registry_pages_load(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Registre Entrada" in response.data

    response = client.get("/registres/entrada")
    assert response.status_code == 200
    assert b"Registres d'entrada" in response.data


def test_create_entry_assigns_sequential_registry_numbers(client, app):
    year = local_today().year % 100

    first_response = create_entry(client, "Ajuntament", "Primera entrada")
    second_response = create_entry(client, "Consell", "Segona entrada")

    assert first_response.status_code == 200
    assert second_response.status_code == 200
    assert b"Modificat" not in first_response.data

    with app.app_context():
        entries = EntryRegistry.query.order_by(EntryRegistry.number).all()
        counter = db.session.get(EntryRegistryCounter, year)

        assert [entry.registry_code for entry in entries] == [f"1/{year:02d}", f"2/{year:02d}"]
        assert counter.current_number == 2


def test_new_entry_form_previews_next_number_and_today(client, app):
    today = local_today()
    year = today.year % 100
    formatted_today = today.strftime("%d/%m/%Y")

    create_entry(client, "Ajuntament", "Primera entrada")

    response = client.get("/registres/entrada/nou")

    assert response.status_code == 200
    assert f"2/{year:02d}".encode() in response.data
    assert formatted_today.encode() in response.data
    assert b"readonly" in response.data
    assert b"csrf_token" in response.data
    assert b"novalidate" in response.data
    assert b'maxlength="2000"' in response.data


def test_new_entry_form_previews_configured_local_date(client, monkeypatch):
    local_date = date(2027, 1, 1)
    monkeypatch.setattr(entry_registry_routes, "local_today", lambda timezone_name: local_date)

    response = client.get("/registres/entrada/nou")

    assert response.status_code == 200
    assert b"1/27" in response.data
    assert b"01/01/2027" in response.data


def test_create_entry_uses_configured_local_date_for_number_and_date(client, app, monkeypatch):
    local_date = date(2027, 1, 1)
    monkeypatch.setattr(entry_registry_routes, "local_today", lambda timezone_name: local_date)

    response = create_entry(client, "Ajuntament", "Entrada en canvi d'any")

    assert response.status_code == 200
    assert b"1/27" in response.data
    assert b"01/01/2027" in response.data

    with app.app_context():
        entry = EntryRegistry.query.one()
        counter = db.session.get(EntryRegistryCounter, 27)

        assert entry.date == local_date
        assert entry.year == 27
        assert entry.registry_code == "1/27"
        assert counter.current_number == 1


def test_create_entry_validates_sender_and_reason_lengths(client, app):
    response = client.post(
        "/registres/entrada/nou",
        data={"sender": "A", "reason": "Motiu valid"},
    )

    assert response.status_code == 200
    assert b"El remitent ha de tenir com a minim 2 caracters." in response.data
    assert b'aria-invalid="true"' in response.data
    assert b'aria-describedby="sender-error"' in response.data

    response = client.post(
        "/registres/entrada/nou",
        data={"sender": "Ajuntament", "reason": "ab"},
    )

    assert response.status_code == 200
    assert b"El motiu ha de tenir com a minim 3 caracters." in response.data

    response = client.post(
        "/registres/entrada/nou",
        data={"sender": "Ajuntament", "reason": "a" * 2001},
    )

    assert response.status_code == 200
    assert b"El motiu no pot superar els 2000 caracters." in response.data

    with app.app_context():
        assert EntryRegistry.query.count() == 0


def test_edit_entry_keeps_registry_number_and_date(client, app):
    year = local_today().year % 100

    create_entry(client, "Ajuntament", "Motiu original")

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
    assert b"Modificat" in response.data

    with app.app_context():
        entry = db.session.get(EntryRegistry, entry_id)

        assert entry.registry_code == original_code
        assert entry.date == original_date
        assert entry.sender == "Ajuntament editat"
        assert entry.reason == "Motiu editat"
        assert entry.updated_at is not None


def test_cancel_entry_keeps_registry_and_hides_it_from_default_list(client, app):
    create_entry(client, "Ajuntament", "Motiu")

    with app.app_context():
        entry_id = EntryRegistry.query.one().id

    response = client.post(
        f"/registres/entrada/{entry_id}/anular",
        data={"cancellation_reason": "Duplicat"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"anul.lat correctament" in response.data
    assert b"Duplicat" in response.data

    with app.app_context():
        entry = db.session.get(EntryRegistry, entry_id)
        assert EntryRegistry.query.count() == 1
        assert entry.is_cancelled is True
        assert entry.cancelled_at is not None
        assert entry.cancellation_reason == "Duplicat"

    default_response = client.get("/registres/entrada")
    cancelled_response = client.get("/registres/entrada?status=cancelled")

    assert b"Ajuntament" not in default_response.data
    assert b"Ajuntament" in cancelled_response.data


def test_detail_page_has_print_button_and_cancellation_modal(client, app):
    create_entry(client, "Ajuntament", "Motiu")

    with app.app_context():
        entry_id = EntryRegistry.query.one().id

    response = client.get(f"/registres/entrada/{entry_id}")

    assert response.status_code == 200
    assert b"window.print()" in response.data
    assert b"cancelEntryModal" in response.data
    assert b"csrf_token" in response.data
    assert b"cancelEntryForm" in response.data
    assert b"cancellationReasonFeedback" in response.data
    assert b'maxlength="1000"' in response.data
    assert b"data-bs-toggle=\"modal\"" in response.data
    assert b"Segur que vols" not in response.data


def test_filters_by_registry_code_sender_reason_and_date(client, app):
    today = local_today()
    yesterday = today - timedelta(days=1)
    tomorrow = today + timedelta(days=1)

    create_entry(client, "Ajuntament", "Obres carrer Major")
    create_entry(client, "Consell", "Subvencio cultura")

    with app.app_context():
        first_entry = EntryRegistry.query.filter_by(sender="Ajuntament").one()
        first_entry.date = yesterday
        db.session.commit()

    response = client.get("/registres/entrada?sender=Ajuntament&reason=Obres")
    assert b"Ajuntament" in response.data
    assert b"Consell" not in response.data

    response = client.get("/registres/entrada?registry_code=2/")
    assert b"Consell" in response.data
    assert b"Ajuntament" not in response.data

    response = client.get(f"/registres/entrada?date_from={today.isoformat()}&date_to={tomorrow.isoformat()}")
    assert b"Consell" in response.data
    assert b"Ajuntament" not in response.data


def test_filter_dates_validate_start_before_end(client):
    today = local_today()
    yesterday = today - timedelta(days=1)

    create_entry(client, "Ajuntament", "Obres carrer Major")
    create_entry(client, "Consell", "Subvencio cultura")

    response = client.get(f"/registres/entrada?date_from={today.isoformat()}&date_to={yesterday.isoformat()}")

    assert response.status_code == 200
    assert b"La data inicial no pot ser posterior a la data final." in response.data
    assert b"Ajuntament" in response.data
    assert b"Consell" in response.data

def test_registry_index_is_paginated(client):
    for number in range(1, 27):
        create_entry(client, f"Remitent {number:02d}", "Motiu")

    first_page = client.get("/registres/entrada")
    second_page = client.get("/registres/entrada?page=2")

    assert b"Remitent 26" in first_page.data
    assert b"Remitent 01" not in first_page.data
    assert b"Remitent 01" in second_page.data
    assert b"Anterior" in second_page.data


def test_export_csv_respects_filters_and_default_active_status(client, app):
    year = local_today().year % 100

    create_entry(client, "Ajuntament", "Obres carrer Major")
    create_entry(client, "Consell", "Subvencio cultura")

    with app.app_context():
        cancelled_entry = EntryRegistry.query.filter_by(sender="Consell").one()
        entry_id = cancelled_entry.id

    client.post(
        f"/registres/entrada/{entry_id}/anular",
        data={"cancellation_reason": "Duplicat"},
    )

    response = client.get("/registres/entrada/exportar.csv?reason=Obres")

    assert response.status_code == 200
    assert response.content_type == "text/csv; charset=utf-8"
    assert "attachment; filename=registres_entrada.csv" in response.headers["Content-Disposition"]
    assert response.data.startswith("\ufeffNumero;Data;Estat;Remitent;Motiu;Hora creacio".encode("utf-8"))
    assert f'=""1/{year:02d}""'.encode() in response.data
    assert b"Ajuntament" in response.data
    assert b"Consell" not in response.data

    response = client.get("/registres/entrada/exportar.csv?status=cancelled")

    assert b"Consell" in response.data
    assert b"Duplicat" in response.data
    assert b"Ajuntament" not in response.data


def test_export_xlsx_respects_filters_and_formats_registry_number_as_text(client):
    year = local_today().year % 100

    create_entry(client, "Ajuntament", "Obres carrer Major")
    create_entry(client, "Consell", "Subvencio cultura")

    response = client.get("/registres/entrada/exportar.xlsx?sender=Ajuntament")

    assert response.status_code == 200
    assert response.content_type == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    assert "attachment; filename=registres_entrada.xlsx" in response.headers["Content-Disposition"]

    workbook = load_workbook(BytesIO(response.data))
    worksheet = workbook.active

    assert worksheet["A1"].value == "Numero"
    assert worksheet["F1"].value == "Hora creacio"
    assert worksheet["A2"].value == f"1/{year:02d}"
    assert worksheet["A2"].number_format == "@"
    assert worksheet["D2"].value == "Ajuntament"
    assert worksheet.max_row == 2


def test_cancelled_entry_cannot_be_edited(client, app):
    create_entry(client, "Ajuntament", "Motiu")

    with app.app_context():
        entry_id = EntryRegistry.query.one().id

    client.post(
        f"/registres/entrada/{entry_id}/anular",
        data={"cancellation_reason": "Error"},
    )
    response = client.post(
        f"/registres/entrada/{entry_id}/editar",
        data={"sender": "Canvi", "reason": "Canvi"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"No es pot editar un registre anul.lat" in response.data

    with app.app_context():
        entry = db.session.get(EntryRegistry, entry_id)
        assert entry.sender == "Ajuntament"


def test_cancel_entry_validates_cancellation_reason_length(client, app):
    create_entry(client, "Ajuntament", "Motiu")

    with app.app_context():
        entry_id = EntryRegistry.query.one().id

    response = client.post(
        f"/registres/entrada/{entry_id}/anular",
        data={"cancellation_reason": "ab"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"minim 3 caracters." in response.data

    response = client.post(
        f"/registres/entrada/{entry_id}/anular",
        data={"cancellation_reason": "a" * 1001},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"no pot superar els 1000 caracters." in response.data

    with app.app_context():
        entry = db.session.get(EntryRegistry, entry_id)
        assert entry.is_cancelled is False
