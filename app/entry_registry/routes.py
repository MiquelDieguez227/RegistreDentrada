from datetime import UTC, date, datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models import EntryRegistry, EntryRegistryCounter


entry_registry_bp = Blueprint(
    "entry_registry",
    __name__,
    url_prefix="/registres/entrada",
)


@entry_registry_bp.get("")
def index():
    registries = EntryRegistry.query.order_by(
        EntryRegistry.year.desc(),
        EntryRegistry.number.desc(),
    ).all()
    return render_template("entry_registry/index.html", registries=registries)


@entry_registry_bp.route("/nou", methods=["GET", "POST"])
def create():
    form_data = {"sender": "", "reason": ""}
    errors = {}
    preview_registry_code, preview_date = _get_entry_registry_preview()

    if request.method == "POST":
        form_data, errors = _validate_entry_registry_form(request.form)
        if not errors:
            entry = EntryRegistry(
                date=date.today(),
                sender=form_data["sender"],
                reason=form_data["reason"],
            )

            try:
                _assign_next_entry_registry_number(entry)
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
        preview_date=preview_date,
        preview_registry_code=preview_registry_code,
    )


@entry_registry_bp.get("/<int:entry_id>")
def detail(entry_id):
    entry = db.get_or_404(EntryRegistry, entry_id)
    return render_template("entry_registry/detail.html", entry=entry)


@entry_registry_bp.route("/<int:entry_id>/editar", methods=["GET", "POST"])
def edit(entry_id):
    entry = db.get_or_404(EntryRegistry, entry_id)
    form_data = {"sender": entry.sender, "reason": entry.reason}
    errors = {}

    if request.method == "POST":
        form_data, errors = _validate_entry_registry_form(request.form)
        if not errors:
            entry.sender = form_data["sender"]
            entry.reason = form_data["reason"]

            try:
                db.session.commit()
            except SQLAlchemyError:
                db.session.rollback()
                flash("No s'han pogut guardar els canvis. Torna-ho a provar.", "danger")
            else:
                flash(f"Registre {entry.registry_code} actualitzat correctament.", "success")
                return redirect(url_for("entry_registry.detail", entry_id=entry.id))

    return render_template(
        "entry_registry/form.html",
        entry=entry,
        errors=errors,
        form_data=form_data,
        is_edit=True,
    )


@entry_registry_bp.post("/<int:entry_id>/eliminar")
def delete(entry_id):
    entry = db.get_or_404(EntryRegistry, entry_id)
    registry_code = entry.registry_code
    db.session.delete(entry)

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash("No s'ha pogut eliminar el registre. Torna-ho a provar.", "danger")
        return redirect(url_for("entry_registry.detail", entry_id=entry.id))

    flash(f"Registre {registry_code} eliminat correctament.", "success")
    return redirect(url_for("entry_registry.index"))


def _validate_entry_registry_form(form):
    form_data = {
        "sender": form.get("sender", "").strip(),
        "reason": form.get("reason", "").strip(),
    }
    errors = {}

    if not form_data["sender"]:
        errors["sender"] = "El remitent es obligatori."
    elif len(form_data["sender"]) > 255:
        errors["sender"] = "El remitent no pot superar els 255 caracters."
    if not form_data["reason"]:
        errors["reason"] = "El motiu es obligatori."

    return form_data, errors


def _assign_next_entry_registry_number(entry):
    year = date.today().year % 100
    if db.session.get_bind().dialect.name == "postgresql":
        number = _assign_next_postgresql_number(year)
    else:
        number = _assign_next_generic_number(year)

    entry.year = year
    entry.number = number
    entry.registry_code = f"{number}/{year:02d}"


def _assign_next_postgresql_number(year):
    now = datetime.now(UTC).replace(tzinfo=None)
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


def _get_entry_registry_preview():
    today = date.today()
    year = today.year % 100
    counter = db.session.get(EntryRegistryCounter, year)
    next_number = 1 if counter is None else counter.current_number + 1

    return f"{next_number}/{year:02d}", today
