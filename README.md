# weapons-wiki

A weapons encyclopedia built with Python and Flask. It has detailed entries with historical backgrounds, classifications, origins and manufacturers for weapons from different eras. Anyone can browse and search it, and admins manage the entries.

Repository: <https://github.com/javoh1837-web/weapons-wiki>

## Features

- Browse weapons in a responsive card grid with pagination
- Search by name or designation, and filter by category
- Detail pages with origin, manufacturer, year introduced, description, history, image and source link
- User accounts: register, log in, log out, profile
- Admin-only create, edit and delete for weapons (delete is POST-only and CSRF-protected)
- Flask-Admin panel at `/admin/` for managing users, restricted to admins
- Seed command to load sample data from JSON
- Test suite with pytest
- Dockerfile for containerized runs

## Tech stack

Python, Flask, Flask-SQLAlchemy, Flask-Migrate, Flask-Login, Flask-WTF, Flask-Admin, SQLite, pytest. The project was scaffolded with [flaskforge](https://github.com/dvrone/flaskforge).

## Getting started

Requires Python 3.9+.

```bash
git clone https://github.com/javoh1837-web/weapons-wiki.git
cd weapons-wiki

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

python manage.py migrate
python manage.py createsuperuser # creates an admin user
python manage.py seed_weapons    # optional: load sample weapons
python manage.py runserver       # http://127.0.0.1:8000
```

Log in at `/accounts/login` with the admin account to add, edit and delete weapons, or open `/admin/` for the admin panel.

## Management commands

| Command | What it does |
| --- | --- |
| `python manage.py runserver` | Start the development server |
| `python manage.py makemigrations -m "msg"` | Create a migration after model changes |
| `python manage.py migrate` | Apply migrations |
| `python manage.py createsuperuser` | Create an admin user |
| `python manage.py seed_weapons [--file PATH]` | Load weapons from JSON; existing names are skipped |
| `python manage.py test [label]` | Run the tests (e.g. `test weapons`) |
| `python manage.py routes` | List all routes |

## Seed data format

`apps/weapons/seed.json` is a list of objects. `name` and `category` are required; the other fields are optional:

```json
{
  "name": "Katana",
  "designation": "",
  "category": "Sword",
  "country_of_origin": "Japan",
  "manufacturer": "",
  "introduced_year": null,
  "description": "...",
  "history": "...",
  "image_url": "",
  "source_url": ""
}
```

## Project structure

```text
apps/
  accounts/   users, registration, login, profile
  main/       home page and /health
  weapons/    Weapon model, views, forms, templates, seed command
config/       settings per environment
core/         app factory helpers, extensions, mixins, admin views
migrations/   database migrations
static/       CSS
templates/    base layout and error pages
tests/        pytest suite
```

## Testing

```bash
python manage.py test
```

Tests run with `APP_ENV=testing` (in-memory SQLite), so they never touch your development database.

## Docker

```bash
docker build -t weapons-wiki .
```

Check the `Dockerfile` for the exposed port and environment variables before running the container in production, and set a strong `SECRET_KEY`.

## Contributing

Issues and pull requests are welcome. Please run `python manage.py test` before submitting.

## License

See [LICENSE](LICENSE).
