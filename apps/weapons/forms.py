from flask_wtf import FlaskForm
from wtforms import IntegerField, StringField, TextAreaField
from wtforms.validators import URL, DataRequired, Length, NumberRange, Optional


class WeaponForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired(), Length(max=120)])
    designation = StringField("Designation", validators=[Optional(), Length(max=100)])
    category = StringField("Category", validators=[DataRequired(), Length(max=80)])
    country_of_origin = StringField(
        "Country of origin", validators=[Optional(), Length(max=100)]
    )
    manufacturer = StringField("Manufacturer", validators=[Optional(), Length(max=150)])
    introduced_year = IntegerField(
        "Year introduced", validators=[Optional(), NumberRange(min=1, max=2100)]
    )
    description = TextAreaField("Description", validators=[Optional()])
    history = TextAreaField("History", validators=[Optional()])
    image_url = StringField(
        "Image URL", validators=[Optional(), URL(), Length(max=500)]
    )
    source_url = StringField(
        "Source URL", validators=[Optional(), URL(), Length(max=500)]
    )
