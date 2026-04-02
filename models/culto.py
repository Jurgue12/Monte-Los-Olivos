from database.db import db
from datetime import date


class Culto(db.Model):
    __tablename__ = "culto"

    id = db.Column(db.Integer, primary_key=True, nullable=False)
    fecha = db.Column(db.Date, default=date.today)
    activo = db.Column(db.Boolean, default=False)
    titulo = db.Column(db.String(200), nullable=True)
