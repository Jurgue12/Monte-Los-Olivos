from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, session
from sqlalchemy.exc import IntegrityError

from models.asistencia import Asistencia
from database.db import db
from services.persona_service import PersonaService
from services.culto_service import CultoService
from services.asistencia_service import AsistenciaService
from config import Config

web_bp = Blueprint("web", __name__)


def _url_servidor():
    return (current_app.config.get("SERVER_BASE_URL") or Config.SERVER_BASE_URL).rstrip("/")


@web_bp.before_request
def admin_guard():
    """
    Protege toda la UI web para que el celular solo use:
    - /escaner (cámara)
    - /scan/<uuid> (registro)
    El resto requiere contraseña de administrador.
    """
    if request.endpoint is None:
        return

    allowed_endpoints = {
        "web.login",
        "web.logout",
        "web.escaner",
        "web.scan",
        "web.registrar_qr",
    }

    if request.endpoint in allowed_endpoints:
        return

    if session.get("admin_authed") is True:
        return

    flash("Para acceder a esta pantalla debes iniciar sesión (administrador).", "warning")
    return redirect(url_for("web.login", next=request.path))


@web_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form.get("password", "")
        if password == Config.ADMIN_PASSWORD:
            session["admin_authed"] = True
            next_url = request.args.get("next") or url_for("web.dashboard")
            return redirect(next_url)

        flash("Contraseña incorrecta.", "danger")

    next_url = request.args.get("next") or url_for("web.dashboard")
    return render_template("login.html", next_url=next_url)


@web_bp.route("/logout", methods=["POST", "GET"])
def logout():
    session.pop("admin_authed", None)
    flash("Sesión de administrador cerrada.", "info")
    return redirect(url_for("web.login"))


@web_bp.route("/")
def dashboard():
    culto = CultoService.obtener_activo()
    asistentes = AsistenciaService.obtener_asistentes()

    return render_template(
        "dashboard.html",
        culto=culto,
        asistentes=asistentes,
        server_base_url=_url_servidor(),
    )


@web_bp.route("/culto/iniciar", methods=["POST"])
def iniciar_culto():
    titulo = request.form.get("titulo")
    CultoService.iniciar(titulo=titulo)
    flash("Culto iniciado correctamente.", "success")
    return redirect(url_for("web.dashboard"))


@web_bp.route("/culto/cerrar", methods=["POST"])
def cerrar_culto():
    CultoService.cerrar()
    flash("Culto cerrado. Quedó guardado en el historial.", "info")
    return redirect(url_for("web.dashboard"))


@web_bp.route("/historial-cultos")
def historial_cultos():
    filas = CultoService.listar_historial()
    return render_template("historial_cultos.html", filas=filas)


@web_bp.route("/historial-cultos/<int:culto_id>")
def detalle_culto(culto_id):
    culto = CultoService.obtener_por_id(culto_id)
    if not culto:
        flash("Culto no encontrado.", "danger")
        return redirect(url_for("web.historial_cultos"))
    asistentes = AsistenciaService.obtener_asistentes(culto_id=culto_id)
    return render_template("detalle_culto.html", culto=culto, asistentes=asistentes)


@web_bp.route("/historial-cultos/editar/<int:culto_id>", methods=["GET", "POST"])
def editar_culto(culto_id):
    culto = CultoService.obtener_por_id(culto_id)
    if not culto:
        flash("Culto no encontrado.", "danger")
        return redirect(url_for("web.historial_cultos"))

    if request.method == "POST":
        titulo = request.form.get("titulo")
        CultoService.editar(culto_id=culto_id, titulo=titulo)
        flash("Culto actualizado.", "success")
        return redirect(url_for("web.detalle_culto", culto_id=culto_id))

    return render_template("editar_culto.html", culto=culto)


@web_bp.route("/historial-cultos/eliminar/<int:culto_id>", methods=["POST"])
def eliminar_culto(culto_id):
    ok = CultoService.eliminar(culto_id=culto_id)
    if not ok:
        flash("No se pudo eliminar el culto. (Puede estar activo o no existe.)", "danger")
        return redirect(url_for("web.detalle_culto", culto_id=culto_id))

    flash("Culto eliminado del historial.", "info")
    return redirect(url_for("web.historial_cultos"))


@web_bp.route("/reporte/pdf")
def generar_reporte_pdf():

    culto = CultoService.obtener_activo()

    if not culto:
        flash("No hay culto activo para exportar.", "warning")
        return redirect(url_for("web.dashboard"))

    asistentes = AsistenciaService.obtener_asistentes()

    archivo = AsistenciaService.generar_reporte_pdf(culto, asistentes)

    return redirect("/" + archivo.replace("\\", "/"))


@web_bp.route("/reporte/pdf/<int:culto_id>")
def generar_reporte_pdf_culto(culto_id):
    culto = CultoService.obtener_por_id(culto_id)
    if not culto:
        flash("Culto no encontrado.", "danger")
        return redirect(url_for("web.historial_cultos"))

    asistentes = AsistenciaService.obtener_asistentes(culto_id=culto_id)
    archivo = AsistenciaService.generar_reporte_pdf(culto, asistentes)

    return redirect("/" + archivo.replace("\\", "/"))


@web_bp.route("/personas")
def personas():

    buscar = request.args.get("buscar", "")
    pagina = int(request.args.get("pagina", 1))

    resultado = PersonaService.listar_paginado(buscar, pagina)

    return render_template(
        "personas.html",
        personas=resultado["items"],
        total_paginas=resultado["total_paginas"],
        total_personas=resultado["total"],
        pagina_actual=pagina,
        buscar=buscar,
    )


@web_bp.route("/personas/crear", methods=["POST"])
def crear_persona():
    try:
        PersonaService.crear(request.form)
        flash("Persona registrada y código QR generado.", "success")
    except IntegrityError:
        db.session.rollback()
        flash("No se pudo guardar: la cédula podría estar duplicada.", "danger")
    return redirect(url_for("web.personas"))


@web_bp.route("/personas/editar/<int:id>", methods=["GET", "POST"])
def editar_persona(id):

    persona = PersonaService.obtener_por_id(id)

    if request.method == "POST":
        try:
            PersonaService.actualizar(id, request.form)
            flash("Datos actualizados.", "success")
        except IntegrityError:
            db.session.rollback()
            flash("No se pudo guardar: revise la cédula (duplicada).", "danger")
        return redirect(url_for("web.personas"))

    return render_template("editar_persona.html", persona=persona)


@web_bp.route("/personas/eliminar/<int:id>", methods=["POST"])
def eliminar_persona(id):
    PersonaService.eliminar(id)
    flash("Persona eliminada.", "info")
    return redirect(url_for("web.personas"))


@web_bp.route("/personas/qr/<int:id>")
def descargar_qr(id):

    persona = PersonaService.obtener_por_id(id)

    return redirect(f"/static/qrs/{persona.uuid}.png")


@web_bp.route("/asistencia/manual/<int:persona_id>")
def marcar_asistencia_manual(persona_id):

    AsistenciaService.registrar_manual(persona_id)

    return redirect(url_for("web.dashboard"))


@web_bp.route("/escaner")
def escaner():
    return render_template("escaner.html", server_base_url=_url_servidor())


@web_bp.route("/asistencia/qr/<uuid_code>")
def registrar_qr(uuid_code):

    resultado = AsistenciaService.registrar_por_uuid(uuid_code)

    return resultado


@web_bp.route("/scan/<uuid_code>")
def scan(uuid_code):

    persona = PersonaService.obtener_por_uuid(uuid_code)
    estado = None

    if not persona:
        estado = "no_persona"
    else:
        culto = CultoService.obtener_activo()
        if not culto:
            estado = "sin_culto"
        else:
            existe = Asistencia.query.filter_by(
                persona_id=persona.id,
                culto_id=culto.id,
            ).first()
            if existe:
                estado = "ya_registrado"
            else:
                AsistenciaService.registrar_manual(persona.id)
                estado = "registrado"

    return render_template(
        "confirmacion.html",
        persona=persona,
        estado=estado,
    )
