from datetime import date, datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models import EntryRegistry, EntryRegistryCounter


main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index():
    return render_template("index.html")


@main_bp.get("/registres/entrada")
def entry_registry_index():
    registries = EntryRegistry.query.order_by(
        EntryRegistry.year.desc(),
        EntryRegistry.number.desc(),
    ).all()
    return render_template("entry_registry/index.html", registries=registries)


@main_bp.route("/registres/entrada/nou", methods=["GET", "POST"])
def entry_registry_create():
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
                return redirect(url_for("main.entry_registry_detail", entry_id=entry.id))

    return render_template(
        "entry_registry/form.html",
        errors=errors,
        form_data=form_data,
        is_edit=False,
        preview_date=preview_date,
        preview_registry_code=preview_registry_code,
    )


@main_bp.get("/registres/entrada/<int:entry_id>")
def entry_registry_detail(entry_id):
    entry = EntryRegistry.query.get_or_404(entry_id)
    return render_template("entry_registry/detail.html", entry=entry)


@main_bp.route("/registres/entrada/<int:entry_id>/editar", methods=["GET", "POST"])
def entry_registry_edit(entry_id):
    entry = EntryRegistry.query.get_or_404(entry_id)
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
                return redirect(url_for("main.entry_registry_detail", entry_id=entry.id))

    return render_template(
        "entry_registry/form.html",
        entry=entry,
        errors=errors,
        form_data=form_data,
        is_edit=True,
    )


@main_bp.post("/registres/entrada/<int:entry_id>/eliminar")
def entry_registry_delete(entry_id):
    entry = EntryRegistry.query.get_or_404(entry_id)
    registry_code = entry.registry_code
    db.session.delete(entry)

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash("No s'ha pogut eliminar el registre. Torna-ho a provar.", "danger")
        return redirect(url_for("main.entry_registry_detail", entry_id=entry.id))

    flash(f"Registre {registry_code} eliminat correctament.", "success")
    return redirect(url_for("main.entry_registry_index"))


@main_bp.get("/registres/sortida")
def output_registry_index():
    return render_template("output_registry/index.html")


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
    stmt = (
        insert(EntryRegistryCounter)
        .values(year=year, current_number=1, updated_at=datetime.utcnow())
        .on_conflict_do_update(
            index_elements=[EntryRegistryCounter.year],
            set_={
                "current_number": EntryRegistryCounter.current_number + 1,
                "updated_at": datetime.utcnow(),
            },
        )
        .returning(EntryRegistryCounter.current_number)
    )
    number = db.session.execute(stmt).scalar_one()

    entry.year = year
    entry.number = number
    entry.registry_code = f"{number}/{year:02d}"


def _get_entry_registry_preview():
    today = date.today()
    year = today.year % 100
    counter = db.session.get(EntryRegistryCounter, year)
    next_number = 1 if counter is None else counter.current_number + 1

    return f"{next_number}/{year:02d}", today
