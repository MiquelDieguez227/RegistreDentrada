from flask import Blueprint, render_template


output_registry_bp = Blueprint(
    "output_registry",
    __name__,
    url_prefix="/registres/sortida",
)


@output_registry_bp.get("")
def index():
    return render_template("output_registry/index.html")
