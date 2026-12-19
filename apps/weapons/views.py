from functools import wraps

from flask import (Blueprint, abort, flash, redirect, render_template, request,
                   url_for)
from flask_login import current_user, login_required

from core.extensions import db

from .forms import WeaponForm
from .models import Weapon

bp = Blueprint("weapons", __name__, url_prefix="/weapons", template_folder="templates")


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if not current_user.is_admin:
            abort(403)
        return view(*args, **kwargs)

    return wrapped


@bp.get("/")
def index():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    page = request.args.get("page", 1, type=int)

    stmt = db.select(Weapon).order_by(Weapon.name)
    if q:
        stmt = stmt.filter(
            Weapon.name.ilike(f"%{q}%") | Weapon.designation.ilike(f"%{q}%")
        )
    if category:
        stmt = stmt.filter_by(category=category)

    pagination = db.paginate(stmt, page=page, per_page=12, error_out=False)
    categories = db.session.scalars(
        db.select(Weapon.category).distinct().order_by(Weapon.category)
    ).all()
    return render_template(
        "weapons/index.html",
        weapons=pagination.items,
        pagination=pagination,
        categories=categories,
        q=q,
        category=category,
    )


@bp.get("/<int:weapon_id>")
def detail(weapon_id):
    weapon = db.get_or_404(Weapon, weapon_id)
    return render_template("weapons/detail.html", weapon=weapon)


@bp.route("/new", methods=["GET", "POST"])
@admin_required
def create():
    form = WeaponForm()
    if form.validate_on_submit():
        weapon = Weapon()
        form.populate_obj(weapon)
        db.session.add(weapon)
        db.session.commit()
        flash("Weapon added.", "success")
        return redirect(url_for("weapons.detail", weapon_id=weapon.id))
    return render_template("weapons/form.html", form=form, title="Add weapon")


@bp.route("/<int:weapon_id>/edit", methods=["GET", "POST"])
@admin_required
def edit(weapon_id):
    weapon = db.get_or_404(Weapon, weapon_id)
    form = WeaponForm(obj=weapon)
    if form.validate_on_submit():
        form.populate_obj(weapon)
        db.session.commit()
        flash("Weapon updated.", "success")
        return redirect(url_for("weapons.detail", weapon_id=weapon.id))
    return render_template("weapons/form.html", form=form, title=f"Edit {weapon.name}")


@bp.post("/<int:weapon_id>/delete")
@admin_required
def delete(weapon_id):
    weapon = db.get_or_404(Weapon, weapon_id)
    db.session.delete(weapon)
    db.session.commit()
    flash("Weapon deleted.", "success")
    return redirect(url_for("weapons.index"))
