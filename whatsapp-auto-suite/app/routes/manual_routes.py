from flask import Blueprint, send_from_directory
import os

manual_bp = Blueprint("manual", __name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(os.path.dirname(BASE_DIR), "docs")


@manual_bp.route("/manual")
def manual():
    return send_from_directory(DOCS_DIR, "USER_MANUAL.md", mimetype="text/markdown")
