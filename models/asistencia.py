from database.db import db
from datetime import datetime
from zoneinfo import ZoneInfo


class Asistencia(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    persona_id = db.Column(
        db.Integer,
        db.ForeignKey("persona.id"),
        nullable=False
    )

    culto_id = db.Column(
        db.Integer,
        db.ForeignKey("culto.id"),
        nullable=False
    )

    fecha_registro = db.Column(
        db.DateTime,
        # Guardamos como "hora local Costa Rica" (naive) para que el reporte
        # muestre correctamente la hora sin convertir en SQLite.
        default=lambda: datetime.now(ZoneInfo("America/Costa_Rica")).replace(tzinfo=None)
    )

    # RELACION CON PERSONA
    persona = db.relationship("Persona")