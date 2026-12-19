from flask import Blueprint, render_template

bp = Blueprint("weapons", __name__, url_prefix="/weapons", template_folder="templates")


@bp.get("/")
def index():
    return render_template("weapons/index.html")
