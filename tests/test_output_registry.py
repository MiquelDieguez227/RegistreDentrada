from datetime import date, timedelta
from io import BytesIO

from openpyxl import load_workbook

from app.datetime_utils import local_today
from app.extensions import db
from app.models import EntryRegistry, EntryRegistryCounter, OutputRegistry, OutputRegistryCounter
from app.output_registry import routes as output_registry_routes


def create_output(client, sender="Ajuntament", recipient="Generalitat", reason="Motiu"):
    return client.post(
        "/registres/sortida/nou",
        data={"sender": sender, "recipient": recipient, "reason": reason},
        follow_redirects=True,
    )


def test_output_registry_page_loads_as_operational(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Registre Sortida" in response.data
    assert b"Properament" not in response.data

    response = client.get("/registres/sortida")
    assert response.status_code == 200
    assert b"Registres de sortida" in response.data


def test_create_output_assigns_sequential_numbers_independent_from_entry(client, app):
    year = local_today().year % 100

    client.post(
        "/registres/entrada/nou",
        data={"sender": "Entrada", "reason": "Registre entrada"},
        follow_redirects=True,
    )
    first_response = create_output(client, "Ajuntament", "Generalitat", "Primera sortida")
    second_response = create_output(client, "Consell", "Diputacio", "Segona sortida")

    assert first_response.status_code == 200
    assert second_response.status_code == 200
    assert b"1/" in first_response.data
    assert b"2/" in second_response.data

    with app.app_context():
        outputs = OutputRegistry.query.order_by(OutputRegistry.number).all()
        output_counter = db.session.get(OutputRegistryCounter, year)
        entry_counter = db.session.get(EntryRegistryCounter, year)

        assert [registry.registry_code for registry in outputs] == [f"1/{year:02d}", f"2/{year:02d}"]
        assert output_counter.current_number == 2
        assert entry_counter.current_number == 1
        assert EntryRegistry.query.count() == 1


def test_new_output_form_previews_configured_local_date(client, monkeypatch):
    local_date = date(2027, 1, 1)
    monkeypatch.setattr(output_registry_routes, "local_today", lambda timezone_name: local_date)

    response = client.get("/registres/sortida/nou")

    assert response.status_code == 200
    assert b"1/27" in response.data
    assert b"01/01/2027" in response.data
    assert b"Destinatari" in response.data
    assert b"csrf_token" in response.data
    assert b"novalidate" in response.data


def test_create_output_uses_configured_local_date_for_number_and_date(client, app, monkeypatch):
    local_date = date(2027, 1, 1)
    monkeypatch.setattr(output_registry_routes, "local_today", lambda timezone_name: local_date)

    response = create_output(client, "Ajuntament", "Generalitat", "Sortida en canvi d'any")

    assert response.status_code == 200
    assert b"1/27" in response.data
    assert b"01/01/2027" in response.data

    with app.app_context():
        registry = OutputRegistry.query.one()
        counter = db.session.get(OutputRegistryCounter, 27)

        assert registry.date == local_date
        assert registry.year == 27
        assert registry.registry_code == "1/27"
        assert counter.current_number == 1


def test_create_output_validates_sender_recipient_and_reason(client, app):
    response = client.post(
        "/registres/sortida/nou",
        data={"sender": "A", "recipient": "Generalitat", "reason": "Motiu valid"},
    )

    assert response.status_code == 200
    assert b"El remitent ha de tenir com a minim 2 caracters." in response.data
    assert b'aria-describedby="sender-error"' in response.data

    response = client.post(
        "/registres/sortida/nou",
        data={"sender": "Ajuntament", "recipient": "G", "reason": "Motiu valid"},
    )

    assert response.status_code == 200
    assert b"El destinatari ha de tenir com a minim 2 caracters." in response.data
    assert b'aria-describedby="recipient-error"' in response.data

    response = client.post(
        "/registres/sortida/nou",
        data={"sender": "Ajuntament", "recipient": "Generalitat", "reason": "ab"},
    )

    assert response.status_code == 200
    assert b"El motiu ha de tenir com a minim 3 caracters." in response.data

    with app.app_context():
        assert OutputRegistry.query.count() == 0


def test_edit_output_keeps_registry_number_and_date(client, app):
    year = local_today().year % 100
    create_output(client, "Ajuntament", "Generalitat", "Motiu original")

    with app.app_context():
        registry = OutputRegistry.query.one()
        registry_id = registry.id
        original_code = registry.registry_code
        original_date = registry.date

    response = client.post(
        f"/registres/sortida/{registry_id}/editar",
        data={"sender": "Ajuntament editat", "recipient": "Generalitat editada", "reason": "Motiu editat"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert f"1/{year:02d}".encode() in response.data
    assert b"Modificat" in response.data

    with app.app_context():
        registry = db.session.get(OutputRegistry, registry_id)

        assert registry.registry_code == original_code
        assert registry.date == original_date
        assert registry.sender == "Ajuntament editat"
        assert registry.recipient == "Generalitat editada"
        assert registry.reason == "Motiu editat"
        assert registry.updated_at is not None


def test_cancel_output_keeps_registry_and_hides_it_from_default_list(client, app):
    create_output(client, "Ajuntament", "Generalitat", "Motiu")

    with app.app_context():
        registry_id = OutputRegistry.query.one().id

    response = client.post(
        f"/registres/sortida/{registry_id}/anular",
        data={"cancellation_reason": "Duplicat"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"anul.lat correctament" in response.data
    assert b"Duplicat" in response.data

    with app.app_context():
        registry = db.session.get(OutputRegistry, registry_id)
        assert OutputRegistry.query.count() == 1
        assert registry.is_cancelled is True
        assert registry.cancelled_at is not None
        assert registry.cancellation_reason == "Duplicat"

    default_response = client.get("/registres/sortida")
    cancelled_response = client.get("/registres/sortida?status=cancelled")

    assert b"Ajuntament" not in default_response.data
    assert b"Ajuntament" in cancelled_response.data


def test_output_detail_has_print_button_and_cancellation_modal(client, app):
    create_output(client, "Ajuntament", "Generalitat", "Motiu")

    with app.app_context():
        registry_id = OutputRegistry.query.one().id

    response = client.get(f"/registres/sortida/{registry_id}")

    assert response.status_code == 200
    assert b"window.print()" in response.data
    assert b"cancelOutputModal" in response.data
    assert b"cancelOutputForm" in response.data
    assert b"cancellationReasonFeedback" in response.data
    assert b'maxlength="1000"' in response.data


def test_filters_by_registry_code_sender_recipient_reason_and_date(client, app):
    today = local_today()
    yesterday = today - timedelta(days=1)
    tomorrow = today + timedelta(days=1)

    create_output(client, "Ajuntament", "Generalitat", "Obres carrer Major")
    create_output(client, "Consell", "Diputacio", "Subvencio cultura")

    with app.app_context():
        first_registry = OutputRegistry.query.filter_by(sender="Ajuntament").one()
        first_registry.date = yesterday
        db.session.commit()

    response = client.get("/registres/sortida?sender=Ajuntament&recipient=Generalitat&reason=Obres")
    assert b"Ajuntament" in response.data
    assert b"Consell" not in response.data

    response = client.get("/registres/sortida?registry_code=2/")
    assert b"Consell" in response.data
    assert b"Ajuntament" not in response.data

    response = client.get(f"/registres/sortida?date_from={today.isoformat()}&date_to={tomorrow.isoformat()}")
    assert b"Consell" in response.data
    assert b"Ajuntament" not in response.data


def test_output_filter_dates_validate_start_before_end(client):
    today = local_today()
    yesterday = today - timedelta(days=1)

    create_output(client, "Ajuntament", "Generalitat", "Obres carrer Major")
    create_output(client, "Consell", "Diputacio", "Subvencio cultura")

    response = client.get(f"/registres/sortida?date_from={today.isoformat()}&date_to={yesterday.isoformat()}")

    assert response.status_code == 200
    assert b"La data inicial no pot ser posterior a la data final." in response.data
    assert b"Ajuntament" in response.data
    assert b"Consell" in response.data


def test_output_registry_index_is_paginated(client):
    for number in range(1, 27):
        create_output(client, f"Remitent {number:02d}", f"Destinatari {number:02d}", "Motiu")

    first_page = client.get("/registres/sortida")
    second_page = client.get("/registres/sortida?page=2")

    assert b"Remitent 26" in first_page.data
    assert b"Remitent 01" not in first_page.data
    assert b"Remitent 01" in second_page.data
    assert b"Anterior" in second_page.data


def test_export_output_csv_respects_filters_and_default_active_status(client, app):
    year = local_today().year % 100

    create_output(client, "Ajuntament", "Generalitat", "Obres carrer Major")
    create_output(client, "Consell", "Diputacio", "Subvencio cultura")

    with app.app_context():
        cancelled_registry = OutputRegistry.query.filter_by(sender="Consell").one()
        registry_id = cancelled_registry.id

    client.post(
        f"/registres/sortida/{registry_id}/anular",
        data={"cancellation_reason": "Duplicat"},
    )

    response = client.get("/registres/sortida/exportar.csv?recipient=Generalitat")

    assert response.status_code == 200
    assert response.content_type == "text/csv; charset=utf-8"
    assert "attachment; filename=registres_sortida.csv" in response.headers["Content-Disposition"]
    assert response.data.startswith("\ufeffNumero;Data;Estat;Remitent;Destinatari;Motiu".encode("utf-8"))
    assert f'=""1/{year:02d}""'.encode() in response.data
    assert b"Ajuntament" in response.data
    assert b"Generalitat" in response.data
    assert b"Consell" not in response.data

    response = client.get("/registres/sortida/exportar.csv?status=cancelled")

    assert b"Consell" in response.data
    assert b"Duplicat" in response.data
    assert b"Ajuntament" not in response.data


def test_export_output_xlsx_respects_filters_and_formats_registry_number_as_text(client):
    year = local_today().year % 100

    create_output(client, "Ajuntament", "Generalitat", "Obres carrer Major")
    create_output(client, "Consell", "Diputacio", "Subvencio cultura")

    response = client.get("/registres/sortida/exportar.xlsx?recipient=Generalitat")

    assert response.status_code == 200
    assert response.content_type == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    assert "attachment; filename=registres_sortida.xlsx" in response.headers["Content-Disposition"]

    workbook = load_workbook(BytesIO(response.data))
    worksheet = workbook.active

    assert worksheet["A1"].value == "Numero"
    assert worksheet["E1"].value == "Destinatari"
    assert worksheet["G1"].value == "Hora creacio"
    assert worksheet["A2"].value == f"1/{year:02d}"
    assert worksheet["A2"].number_format == "@"
    assert worksheet["D2"].value == "Ajuntament"
    assert worksheet["E2"].value == "Generalitat"
    assert worksheet.max_row == 2


def test_cancelled_output_cannot_be_edited(client, app):
    create_output(client, "Ajuntament", "Generalitat", "Motiu")

    with app.app_context():
        registry_id = OutputRegistry.query.one().id

    client.post(
        f"/registres/sortida/{registry_id}/anular",
        data={"cancellation_reason": "Error"},
    )
    response = client.post(
        f"/registres/sortida/{registry_id}/editar",
        data={"sender": "Canvi", "recipient": "Canvi", "reason": "Canvi"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"No es pot editar un registre anul.lat" in response.data

    with app.app_context():
        registry = db.session.get(OutputRegistry, registry_id)
        assert registry.sender == "Ajuntament"
        assert registry.recipient == "Generalitat"


def test_cancel_output_validates_cancellation_reason_length(client, app):
    create_output(client, "Ajuntament", "Generalitat", "Motiu")

    with app.app_context():
        registry_id = OutputRegistry.query.one().id

    response = client.post(
        f"/registres/sortida/{registry_id}/anular",
        data={"cancellation_reason": "ab"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"minim 3 caracters." in response.data

    response = client.post(
        f"/registres/sortida/{registry_id}/anular",
        data={"cancellation_reason": "a" * 1001},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"no pot superar els 1000 caracters." in response.data

    with app.app_context():
        registry = db.session.get(OutputRegistry, registry_id)
        assert registry.is_cancelled is False
