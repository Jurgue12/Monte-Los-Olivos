from database.db import db
import uuid
from datetime import datetime


class Persona(db.Model):
    __tablename__ = "persona"

    id = db.Column(db.Integer, primary_key=True)
    uuid = db.Column(db.String(36), unique=True, nullable=False, default=lambda: str(uuid.uuid4()))
    cedula = db.Column(db.String(20), unique=True, nullable=True)
    nombre = db.Column(db.String(100), nullable=False)
    apellido = db.Column(db.String(100))
    telefono = db.Column(db.String(20))
    fecha_nacimiento = db.Column(db.Date, nullable=True)
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow)
    rol = db.Column(db.String(20), default="asistente", nullable=False)
    ultimo_registro_asistencia = db.Column(db.DateTime, nullable=True)

    def nombre_completo(self):
        parts = [self.nombre or "", self.apellido or ""]
        return " ".join(p for p in parts if p).strip() or (self.nombre or "")
