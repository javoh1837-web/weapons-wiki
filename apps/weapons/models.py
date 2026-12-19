from core.extensions import db
from core.mixins import TimestampMixin


class Weapon(TimestampMixin, db.Model):
    __tablename__ = "weapons"

    id = db.Column(db.Integer, primary_key=True)

    # Basic information
    name = db.Column(db.String(120), nullable=False, index=True)
    designation = db.Column(db.String(100), nullable=True)
    category = db.Column(db.String(80), nullable=False, index=True)

    # Origin and manufacturer
    country_of_origin = db.Column(db.String(100), nullable=True)
    manufacturer = db.Column(db.String(150), nullable=True)

    # Historical information
    introduced_year = db.Column(db.Integer, nullable=True)
    description = db.Column(db.Text, nullable=True)
    history = db.Column(db.Text, nullable=True)

    # Media and references
    image_url = db.Column(db.String(500), nullable=True)
    source_url = db.Column(db.String(500), nullable=True)

    def __repr__(self):
        return f"<Weapon {self.id} {self.name!r}>"
