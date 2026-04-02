from datetime import datetime

from sqlalchemy import or_

from models.persona import Persona
from database.db import db
from config import Config
import qrcode
import os


def _parse_fecha_nacimiento(val):
    if not val or not str(val).strip():
        return None
    try:
        return datetime.strptime(str(val)[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


class PersonaService:

    @staticmethod
    def crear(data):

        persona = Persona(
            cedula=(data.get("cedula") or "").strip() or None,
            nombre=data["nombre"].strip(),
            apellido=(data.get("apellido") or "").strip() or None,
            telefono=(data.get("telefono") or "").strip() or None,
            fecha_nacimiento=_parse_fecha_nacimiento(data.get("fecha_nacimiento")),
            rol=(data.get("rol") or "asistente").strip(),
        )

        db.session.add(persona)
        db.session.commit()

        PersonaService.generar_qr(persona.uuid)

        return persona

    @staticmethod
    def listar():
        return Persona.query.all()

    @staticmethod
    def listar_paginado(buscar="", pagina=1, por_pagina=10):

        query = Persona.query

        if buscar:
            b = f"%{buscar.strip()}%"
            query = query.filter(
                or_(
                    Persona.nombre.ilike(b),
                    Persona.apellido.ilike(b),
                    Persona.cedula.ilike(b),
                    Persona.telefono.ilike(b),
                )
            )

        query = query.order_by(Persona.nombre.asc())
        total = query.count()

        items = query.offset((pagina - 1) * por_pagina).limit(por_pagina).all()

        total_paginas = (total // por_pagina) + (1 if total % por_pagina else 0)
        if total_paginas == 0:
            total_paginas = 1

        return {
            "items": items,
            "total": total,
            "total_paginas": total_paginas,
        }

    @staticmethod
    def generar_qr(uuid_code):

        base = Config.SERVER_BASE_URL.rstrip("/")
        try:
            from flask import has_app_context, current_app

            if has_app_context():
                cfg = current_app.config.get("SERVER_BASE_URL")
                if cfg:
                    base = str(cfg).rstrip("/")
        except RuntimeError:
            pass

        url = f"{base}/scan/{uuid_code}"

        carpeta = "static/qrs"
        os.makedirs(carpeta, exist_ok=True)

        img = qrcode.make(url)

        img.save(f"{carpeta}/{uuid_code}.png")

    @staticmethod
    def obtener_por_uuid(uuid_code):

        return Persona.query.filter_by(uuid=uuid_code).first()

    @staticmethod
    def obtener_por_id(id):

        return Persona.query.get(id)

    @staticmethod
    def actualizar(id, data):

        persona = Persona.query.get(id)

        if persona:
            persona.cedula = (data.get("cedula") or "").strip() or None
            persona.nombre = data["nombre"].strip()
            persona.apellido = (data.get("apellido") or "").strip() or None
            persona.telefono = (data.get("telefono") or "").strip() or None
            persona.fecha_nacimiento = _parse_fecha_nacimiento(data.get("fecha_nacimiento"))
            persona.rol = (data.get("rol") or "asistente").strip()

            db.session.commit()

            PersonaService.generar_qr(persona.uuid)

    @staticmethod
    def eliminar(id):

        persona = Persona.query.get(id)

        if persona:
            db.session.delete(persona)
            db.session.commit()
