from datetime import datetime

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter

from models.asistencia import Asistencia
from models.persona import Persona
from services.culto_service import CultoService
from database.db import db
from zoneinfo import ZoneInfo

import os


class AsistenciaService:

    @staticmethod
    def _ahora_costa_rica_naive():
        # Naive datetime ya en hora local para SQLite y reportes.
        return datetime.now(ZoneInfo("America/Costa_Rica")).replace(tzinfo=None)

    @staticmethod
    def _marcar_ultima_asistencia(persona_id):
        p = Persona.query.get(persona_id)
        if p:
            p.ultimo_registro_asistencia = AsistenciaService._ahora_costa_rica_naive()
            db.session.add(p)

    @staticmethod
    def registrar_manual(persona_id):

        culto = CultoService.obtener_activo()

        if not culto:
            return

        existe = Asistencia.query.filter_by(
            persona_id=persona_id,
            culto_id=culto.id
        ).first()

        if not existe:
            nueva = Asistencia(
                persona_id=persona_id,
                culto_id=culto.id
            )

            db.session.add(nueva)
            AsistenciaService._marcar_ultima_asistencia(persona_id)
            db.session.commit()

    @staticmethod
    def registrar_por_uuid(uuid_code):

        culto = CultoService.obtener_activo()

        if not culto:
            return "No hay culto activo"

        persona = Persona.query.filter_by(uuid=uuid_code).first()

        if not persona:
            return "Persona no existe"

        existe = Asistencia.query.filter_by(
            persona_id=persona.id,
            culto_id=culto.id
        ).first()

        if existe:
            return "Ya registrado"

        nueva = Asistencia(
            persona_id=persona.id,
            culto_id=culto.id
        )

        db.session.add(nueva)
        AsistenciaService._marcar_ultima_asistencia(persona.id)
        db.session.commit()

        return "Asistencia registrada"

    @staticmethod
    def obtener_asistentes(culto_id=None):

        if culto_id is not None:
            return Asistencia.query.filter_by(culto_id=culto_id).order_by(Asistencia.fecha_registro.asc()).all()

        culto = CultoService.obtener_activo()

        if not culto:
            return []

        return Asistencia.query.filter_by(culto_id=culto.id).order_by(Asistencia.fecha_registro.asc()).all()

    @staticmethod
    def generar_reporte_pdf(culto, asistencias):

        ruta = "static/reportes"
        os.makedirs(ruta, exist_ok=True)

        filename = f"{ruta}/reporte_culto_{culto.id}.pdf"

        doc = SimpleDocTemplate(filename, pagesize=letter)

        elements = []
        styles = getSampleStyleSheet()

        # Cabecera
        elements.append(Paragraph("Iglesia Monte los Olivos", styles["Title"]))
        elements.append(Spacer(1, 6))
        elements.append(Paragraph("Reporte de Asistencia", styles["Heading2"]))
        elements.append(Spacer(1, 12))

        titulo = culto.titulo or "Culto"
        elements.append(Paragraph(f"{titulo}", styles["Heading3"]))
        elements.append(Spacer(1, 6))
        elements.append(Paragraph(f"Fecha del culto: {culto.fecha.strftime('%d/%m/%Y')}", styles["Normal"]))
        elements.append(Paragraph(f"Total asistencias registradas: {len(asistencias)}", styles["Normal"]))
        elements.append(Paragraph(f"Generado: {AsistenciaService._ahora_costa_rica_naive().strftime('%d/%m/%Y %H:%M:%S')} (CR)", styles["Normal"]))
        elements.append(Spacer(1, 12))

        data = [["Cédula", "Nombre completo", "Rol", "Fecha y hora (CR)"]]

        for asistencia in asistencias:

            persona = Persona.query.get(asistencia.persona_id)

            data.append([
                persona.cedula or "—",
                persona.nombre_completo(),
                persona.rol or "—",
                asistencia.fecha_registro.strftime("%d/%m/%Y %H:%M:%S") if asistencia.fecha_registro else "—",
            ])

        table = Table(data, colWidths=[80, 220, 80, 150])

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a1a1a")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#d4af37")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#2b2b2b")),
            ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor("#d4af37")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f5f5")]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (0, 0), (-1, 0), "CENTER"),
            ("ALIGN", (0, 1), (0, -1), "CENTER"),
        ]))

        elements.append(table)

        doc.build(elements)

        return filename
