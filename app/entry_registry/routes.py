import csv
from datetime import date
from io import BytesIO, StringIO
from urllib.parse import urlencode

from flask import Blueprint, Response, current_app, flash, redirect, render_template, request, stream_with_context, url_for
from openpyxl import Workbook
from openpyxl.cell import WriteOnlyCell
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.datetime_utils import format_local_datetime, format_local_time, local_today
from app.models import EntryRegistry, EntryRegistryCounter, utc_now


PER_PAGE = 25
EXPORT_BATCH_SIZE = 500
MIN_SENDER_LENGTH = 2
MAX_SENDER_LENGTH = 255
MIN_REASON_LENGTH = 3
MAX_REASON_LENGTH = 2000
MIN_CANCELLATION_REASON_LENGTH = 3
MAX_CANCELLATION_REASON_LENGTH = 1000
EXPORT_HEADERS = [
    "Numero",
    "Data",
    "Estat",
    "Remitent",
    "Motiu",
    "Hora creacio",
    "Modificat",
    "Anul.lat",
    "Motiu anul.lacio",
]


entry_registry_bp = Blueprint(
    "entry_registry",
    __name__,
    url_prefix="/registres/entrada",
)


@entry_registry_bp.get("")
def index():
    filters, filter_errors = _get_entry_registry_filters(request.args)
    pagination = _get_filtered_entry_registry_query(filters).paginate(
        page=request.args.get("page", 1, type=int),
        per_page=PER_PAGE,
        error_out=False,
    )
    query_args = request.args.to_dict(flat=True)
    query_args.pop("page", None)

    return render_template(
        "entry_registry/index.html",
        filter_errors=filter_errors,
        filters=filters,
        pagination=pagination,
        pagination_query=urlencode(query_args),
        registries=pagination.items,
    )


@entry_registry_bp.get("/exportar.csv")
def export_csv():
    filters, _filter_errors = _get_entry_registry_filters(request.args)
    timezone_name = current_app.config["APP_TIMEZONE"]
    query = _get_filtered_entry_registry_query(filters).yield_per(EXPORT_BATCH_SIZE)

    def generate():
        output = StringIO()
        writer = csv.writer(output, delimiter=";", lineterminator="\n")
        output.write("\ufeff")
        writer.writerow(EXPORT_HEADERS)
        yield output.getvalue()
        output.seek(0)
        output.truncate(0)

        for entry in query:
            writer.writerow(_get_entry_registry_export_row(entry, timezone_name, formula_safe_registry_code=True))
            yield output.getvalue()
            output.seek(0)
            output.truncate(0)

    return Response(
        stream_with_context(generate()),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=registres_entrada.csv"},
    )


@entry_registry_bp.get("/exportar.xlsx")
def export_xlsx():
    filters, _filter_errors = _get_entry_registry_filters(request.args)
    query = _get_filtered_entry_registry_query(filters).yield_per(EXPORT_BATCH_SIZE)
    timezone_name = current_app.config["APP_TIMEZONE"]
    workbook = Workbook(write_only=True)
    worksheet = workbook.create_sheet(title="Registres entrada")
    worksheet.append(EXPORT_HEADERS)
    for entry in query:
        row = _get_entry_registry_export_row(entry, timezone_name)
        registry_cell = WriteOnlyCell(worksheet, value=row[0])
        registry_cell.number_format = "@"
        worksheet.append([registry_cell, *row[1:]])

    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    return Response(
        output.getvalue(),
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=registres_entrada.xlsx"},
    )


@entry_registry_bp.route("/nou", methods=["GET", "POST"])
def create():
    form_data = {"sender": "", "reason": ""}
    errors = {}
    timezone_name = current_app.config["APP_TIMEZONE"]
    preview_registry_code, preview_date = _get_entry_registry_preview(timezone_name)

    if request.method == "POST":
        form_data, errors = _validate_entry_registry_form(request.form)
        if not errors:
            registry_date = local_today(timezone_name)
            entry = EntryRegistry(
                date=registry_date,
                sender=form_data["sender"],
                reason=form_data["reason"],
            )

            try:
                _assign_next_entry_registry_number(entry, registry_date)
                db.session.add(entry)
                db.session.commit()
            except SQLAlchemyError:
                db.session.rollback()
                flash("No s'ha pogut guardar el registre. Torna-ho a provar.", "danger")
            else:
                flash(f"Registre {entry.registry_code} creat correctament.", "success")
                return redirect(url_for("entry_registry.detail", entry_id=entry.id))

    return render_template(
        "entry_registry/form.html",
        errors=errors,
        form_data=form_data,
        is_edit=False,
        max_reason_length=MAX_REASON_LENGTH,
        preview_date=preview_date,
        preview_registry_code=preview_registry_code,
    )


@entry_registry_bp.get("/<int:entry_id>")
def detail(entry_id):
    entry = db.get_or_404(EntryRegistry, entry_id)
    return render_template(
        "entry_registry/detail.html",
        entry=entry,
        max_cancellation_reason_length=MAX_CANCELLATION_REASON_LENGTH,
    )


@entry_registry_bp.route("/<int:entry_id>/editar", methods=["GET", "POST"])
def edit(entry_id):
    entry = db.get_or_404(EntryRegistry, entry_id)
    if entry.is_cancelled:
        flash("No es pot editar un registre anul.lat.", "warning")
        return redirect(url_for("entry_registry.detail", entry_id=entry.id))

    form_data = {"sender": entry.sender, "reason": entry.reason}
    errors = {}

    if request.method == "POST":
        form_data, errors = _validate_entry_registry_form(request.form)
        if not errors:
            has_changes = entry.sender != form_data["sender"] or entry.reason != form_data["reason"]
            entry.sender = form_data["sender"]
            entry.reason = form_data["reason"]
            if has_changes:
                entry.updated_at = utc_now()

            try:
                db.session.commit()
            except SQLAlchemyError:
                db.session.rollback()
                flash("No s'han pogut guardar els canvis. Torna-ho a provar.", "danger")
            else:
                if has_changes:
                    flash(f"Registre {entry.registry_code} actualitzat correctament.", "success")
                else:
                    flash("No s'han detectat canvis al registre.", "info")
                return redirect(url_for("entry_registry.detail", entry_id=entry.id))

    return render_template(
        "entry_registry/form.html",
        entry=entry,
        errors=errors,
        form_data=form_data,
        is_edit=True,
        max_reason_length=MAX_REASON_LENGTH,
    )


@entry_registry_bp.post("/<int:entry_id>/anular")
def cancel(entry_id):
    entry = db.get_or_404(EntryRegistry, entry_id)
    cancellation_reason = request.form.get("cancellation_reason", "").strip()

    if entry.is_cancelled:
        flash(f"El registre {entry.registry_code} ja estava anul.lat.", "warning")
        return redirect(url_for("entry_registry.detail", entry_id=entry.id))

    validation_error = _validate_cancellation_reason(cancellation_reason)
    if validation_error:
        flash(validation_error, "danger")
        return redirect(url_for("entry_registry.detail", entry_id=entry.id))

    entry.is_cancelled = True
    entry.cancelled_at = utc_now()
    entry.cancellation_reason = cancellation_reason

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash("No s'ha pogut anul.lar el registre. Torna-ho a provar.", "danger")
        return redirect(url_for("entry_registry.detail", entry_id=entry.id))

    flash(f"Registre {entry.registry_code} anul.lat correctament.", "success")
    return redirect(url_for("entry_registry.detail", entry_id=entry.id))


def _get_entry_registry_filters(args):
    filters = {
        "registry_code": args.get("registry_code", "").strip(),
        "sender": args.get("sender", "").strip(),
        "reason": args.get("reason", "").strip(),
        "date_from": args.get("date_from", "").strip(),
        "date_to": args.get("date_to", "").strip(),
        "status": args.get("status", "active").strip() or "active",
    }
    errors = {}

    if filters["status"] not in {"active", "cancelled", "all"}:
        filters["status"] = "active"

    for field in ("date_from", "date_to"):
        if filters[field]:
            try:
                filters[f"{field}_date"] = date.fromisoformat(filters[field])
            except ValueError:
                errors[field] = "Data no valida."
                filters[f"{field}_date"] = None
        else:
            filters[f"{field}_date"] = None

    if (
        filters["date_from_date"]
        and filters["date_to_date"]
        and filters["date_from_date"] > filters["date_to_date"]
    ):
        errors["date_from"] = "La data inicial no pot ser posterior a la data final."
        filters["date_from_date"] = None
        filters["date_to_date"] = None

    return filters, errors


def _apply_entry_registry_filters(query, filters):
    if filters["registry_code"]:
        query = query.filter(EntryRegistry.registry_code.ilike(f"%{filters['registry_code']}%"))
    if filters["sender"]:
        query = query.filter(EntryRegistry.sender.ilike(f"%{filters['sender']}%"))
    if filters["reason"]:
        query = query.filter(EntryRegistry.reason.ilike(f"%{filters['reason']}%"))
    if filters["date_from_date"]:
        query = query.filter(EntryRegistry.date >= filters["date_from_date"])
    if filters["date_to_date"]:
        query = query.filter(EntryRegistry.date <= filters["date_to_date"])

    if filters["status"] == "active":
        query = query.filter(EntryRegistry.is_cancelled.is_(False))
    elif filters["status"] == "cancelled":
        query = query.filter(EntryRegistry.is_cancelled.is_(True))

    return query


def _get_filtered_entry_registry_query(filters):
    return _apply_entry_registry_filters(EntryRegistry.query, filters).order_by(
        EntryRegistry.year.desc(),
        EntryRegistry.number.desc(),
    )


def _get_entry_registry_export_row(entry, timezone_name, formula_safe_registry_code=False):
    registry_code = f'="{entry.registry_code}"' if formula_safe_registry_code else entry.registry_code

    return [
        registry_code,
        entry.date.strftime("%d/%m/%Y"),
        "Anul.lat" if entry.is_cancelled else "Actiu",
        entry.sender,
        entry.reason,
        format_local_time(entry.created_at, timezone_name),
        format_local_datetime(entry.updated_at, timezone_name),
        format_local_datetime(entry.cancelled_at, timezone_name),
        entry.cancellation_reason or "",
    ]


def _validate_entry_registry_form(form):
    form_data = {
        "sender": form.get("sender", "").strip(),
        "reason": form.get("reason", "").strip(),
    }
    errors = {}

    if not form_data["sender"]:
        errors["sender"] = "El remitent es obligatori."
    elif len(form_data["sender"]) < MIN_SENDER_LENGTH:
        errors["sender"] = f"El remitent ha de tenir com a minim {MIN_SENDER_LENGTH} caracters."
    elif len(form_data["sender"]) > MAX_SENDER_LENGTH:
        errors["sender"] = f"El remitent no pot superar els {MAX_SENDER_LENGTH} caracters."
    if not form_data["reason"]:
        errors["reason"] = "El motiu es obligatori."
    elif len(form_data["reason"]) < MIN_REASON_LENGTH:
        errors["reason"] = f"El motiu ha de tenir com a minim {MIN_REASON_LENGTH} caracters."
    elif len(form_data["reason"]) > MAX_REASON_LENGTH:
        errors["reason"] = f"El motiu no pot superar els {MAX_REASON_LENGTH} caracters."

    return form_data, errors


def _validate_cancellation_reason(cancellation_reason):
    if not cancellation_reason:
        return "Cal indicar el motiu de l'anul.lacio."
    if len(cancellation_reason) < MIN_CANCELLATION_REASON_LENGTH:
        return f"El motiu de l'anul.lacio ha de tenir com a minim {MIN_CANCELLATION_REASON_LENGTH} caracters."
    if len(cancellation_reason) > MAX_CANCELLATION_REASON_LENGTH:
        return f"El motiu de l'anul.lacio no pot superar els {MAX_CANCELLATION_REASON_LENGTH} caracters."

    return None


def _assign_next_entry_registry_number(entry, registry_date):
    year = registry_date.year % 100
    if db.session.get_bind().dialect.name == "postgresql":
        number = _assign_next_postgresql_number(year)
    else:
        number = _assign_next_generic_number(year)

    entry.year = year
    entry.number = number
    entry.registry_code = f"{number}/{year:02d}"


def _assign_next_postgresql_number(year):
    now = utc_now()
    stmt = (
        insert(EntryRegistryCounter)
        .values(year=year, current_number=1, updated_at=now)
        .on_conflict_do_update(
            index_elements=[EntryRegistryCounter.year],
            set_={
                "current_number": EntryRegistryCounter.current_number + 1,
                "updated_at": now,
            },
        )
        .returning(EntryRegistryCounter.current_number)
    )
    return db.session.execute(stmt).scalar_one()


def _assign_next_generic_number(year):
    counter = db.session.get(EntryRegistryCounter, year)
    if counter is None:
        counter = EntryRegistryCounter(year=year, current_number=1)
        db.session.add(counter)
    else:
        counter.current_number += 1

    return counter.current_number


def _get_entry_registry_preview(timezone_name):
    today = local_today(timezone_name)
    year = today.year % 100
    counter = db.session.get(EntryRegistryCounter, year)
    next_number = 1 if counter is None else counter.current_number + 1

    return f"{next_number}/{year:02d}", today
