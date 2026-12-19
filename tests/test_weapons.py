import pytest

from apps.accounts.models import User
from apps.weapons.models import Weapon
from core.extensions import db


def _make_user(app, email, password="password123", is_admin=False):
    with app.app_context():
        user = User(email=email, is_admin=is_admin)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()


def _login(client, email, password="password123"):
    return client.post("/accounts/login", data={"email": email, "password": password})


@pytest.fixture
def weapon_id(app):
    with app.app_context():
        w = Weapon(
            name="Mosin-Nagant",
            designation="M1891",
            category="Rifle",
            country_of_origin="Russia",
            introduced_year=1891,
        )
        other = Weapon(name="Katana", category="Sword", country_of_origin="Japan")
        db.session.add_all([w, other])
        db.session.commit()
        return w.id


@pytest.fixture
def admin_client(app, client):
    _make_user(app, "admin@example.com", is_admin=True)
    _login(client, "admin@example.com")
    return client


@pytest.fixture
def user_client(app, client):
    _make_user(app, "user@example.com")
    _login(client, "user@example.com")
    return client


NEW_WEAPON = {"name": "Colt M1911", "category": "Pistol", "introduced_year": "1911"}


# --- public pages ---


def test_index_lists_weapons(client, weapon_id):
    resp = client.get("/weapons/")
    assert resp.status_code == 200
    assert b"Mosin-Nagant" in resp.data and b"Katana" in resp.data


def test_index_search(client, weapon_id):
    resp = client.get("/weapons/?q=mosin")
    assert b"Mosin-Nagant" in resp.data
    assert b"Katana" not in resp.data


def test_index_category_filter(client, weapon_id):
    resp = client.get("/weapons/?category=Sword")
    assert b"Katana" in resp.data
    assert b"Mosin-Nagant" not in resp.data


def test_detail(client, weapon_id):
    resp = client.get(f"/weapons/{weapon_id}")
    assert resp.status_code == 200
    assert b"Mosin-Nagant" in resp.data


def test_detail_404(client):
    assert client.get("/weapons/9999").status_code == 404


def test_javascript_urls_not_rendered(app, client):
    with app.app_context():
        w = Weapon(name="Evil", category="Test", source_url="javascript:alert(1)")
        db.session.add(w)
        db.session.commit()
        wid = w.id
    resp = client.get(f"/weapons/{wid}")
    assert b"javascript:" not in resp.data


# --- anonymous users ---


@pytest.mark.parametrize(
    "method,path",
    [
        ("get", "/weapons/new"),
        ("post", "/weapons/new"),
        ("get", "/weapons/{id}/edit"),
        ("post", "/weapons/{id}/delete"),
    ],
)
def test_anonymous_redirected_to_login(client, weapon_id, method, path):
    resp = getattr(client, method)(path.format(id=weapon_id))
    assert resp.status_code == 302
    assert "/accounts/login" in resp.headers["Location"]


# --- non-admin users ---


@pytest.mark.parametrize(
    "method,path",
    [
        ("get", "/weapons/new"),
        ("post", "/weapons/new"),
        ("get", "/weapons/{id}/edit"),
        ("post", "/weapons/{id}/delete"),
    ],
)
def test_non_admin_forbidden(user_client, weapon_id, method, path):
    resp = getattr(user_client, method)(path.format(id=weapon_id))
    assert resp.status_code == 403


# --- admin CRUD ---


def test_admin_create(app, admin_client):
    resp = admin_client.post("/weapons/new", data=NEW_WEAPON)
    assert resp.status_code == 302
    with app.app_context():
        w = db.session.execute(
            db.select(Weapon).filter_by(name="Colt M1911")
        ).scalar_one()
        assert w.category == "Pistol" and w.introduced_year == 1911


def test_admin_create_validation_error(app, admin_client):
    resp = admin_client.post("/weapons/new", data={"name": "", "category": ""})
    assert resp.status_code == 200  # form re-rendered with errors
    with app.app_context():
        assert db.session.scalar(db.select(db.func.count(Weapon.id))) == 0


def test_admin_edit(app, admin_client, weapon_id):
    data = {"name": "Mosin-Nagant", "category": "Bolt-action rifle"}
    resp = admin_client.post(f"/weapons/{weapon_id}/edit", data=data)
    assert resp.status_code == 302
    with app.app_context():
        assert db.session.get(Weapon, weapon_id).category == "Bolt-action rifle"


def test_admin_delete(app, admin_client, weapon_id):
    resp = admin_client.post(f"/weapons/{weapon_id}/delete")
    assert resp.status_code == 302
    with app.app_context():
        assert db.session.get(Weapon, weapon_id) is None


def test_seed_weapons_is_idempotent(app):
    runner = app.test_cli_runner()
    first = runner.invoke(args=["seed_weapons"])
    assert first.exit_code == 0 and "Added 8" in first.output
    second = runner.invoke(args=["seed_weapons"])
    assert "Added 0, skipped 8" in second.output
