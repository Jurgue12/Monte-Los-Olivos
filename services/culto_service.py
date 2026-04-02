from models.culto import Culto
from models.asistencia import Asistencia
from database.db import db
from sqlalchemy import func
from datetime import date


class CultoService:

    @staticmethod
    def iniciar(titulo=None):
        Culto.query.update({"activo": False})

        culto = Culto(
            fecha=date.today(),
            activo=True,
            titulo=(titulo or "").strip() or None,
        )
        db.session.add(culto)
        db.session.commit()
        return culto

    @staticmethod
    def obtener_activo():
        return Culto.query.filter_by(activo=True).first()

    @staticmethod
    def obtener_por_id(culto_id):
        return Culto.query.get(culto_id)

    @staticmethod
    def cerrar():
        culto = CultoService.obtener_activo()
        if culto:
            culto.activo = False
            db.session.commit()

    @staticmethod
    def editar(culto_id, titulo=None):
        culto = CultoService.obtener_por_id(culto_id)
        if not culto:
            return None
        culto.titulo = (titulo or "").strip() or None
        db.session.commit()
        return culto

    @staticmethod
    def eliminar(culto_id):
        culto = CultoService.obtener_por_id(culto_id)
        if not culto:
            return False

        # Evita eliminar un culto activo para no romper el registro en curso.
        if culto.activo:
            return False

        Asistencia.query.filter_by(culto_id=culto.id).delete()
        db.session.delete(culto)
        db.session.commit()
        return True

    @staticmethod
    def listar_historial():
        """Todos los cultos con cantidad de asistencias (orden reciente primero)."""
        q = (
            db.session.query(Culto, func.count(Asistencia.id).label("total_asistencias"))
            .outerjoin(Asistencia, Asistencia.culto_id == Culto.id)
            .group_by(Culto.id)
            .order_by(Culto.fecha.desc(), Culto.id.desc())
        )
        return q.all()
