from pathlib import Path

from flask import Blueprint, render_template, send_from_directory


main_bp = Blueprint("main", __name__)
PROJECT_ROOT = Path(__file__).resolve().parents[2]


@main_bp.get("/")
def index():
    return render_template("index.html")


@main_bp.get("/img/<path:filename>")
def project_image(filename):
    return send_from_directory(PROJECT_ROOT / "img", filename)
