import json
from pathlib import Path

import click
from flask.cli import with_appcontext

from core.extensions import db

from .models import Weapon

DEFAULT_FILE = Path(__file__).parent / "seed.json"
FIELDS = {
    "name",
    "designation",
    "category",
    "country_of_origin",
    "manufacturer",
    "introduced_year",
    "description",
    "history",
    "image_url",
    "source_url",
}


@click.command("seed_weapons")
@click.option(
    "--file",
    "path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=DEFAULT_FILE,
    show_default=True,
    help="JSON file containing a list of weapons.",
)
@with_appcontext
def seed_weapons(path):
    """Load weapons from a JSON file (existing names are skipped)."""
    items = json.loads(path.read_text(encoding="utf-8"))
    existing = set(db.session.scalars(db.select(Weapon.name)))
    added = skipped = 0
    for item in items:
        if not item.get("name") or not item.get("category"):
            click.echo(f"Skipping entry without name/category: {item}")
            skipped += 1
            continue
        if item["name"] in existing:
            skipped += 1
            continue
        db.session.add(Weapon(**{k: v for k, v in item.items() if k in FIELDS}))
        existing.add(item["name"])
        added += 1
    db.session.commit()
    click.echo(f"Added {added}, skipped {skipped}.")


commands = [seed_weapons]
