import os

from flask import Flask
from config import Config
from database.db import db
from database.migrate import run_sqlite_migrations

from routes.web_routes import web_bp


app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

app.register_blueprint(web_bp)

with app.app_context():
    db.create_all()
    run_sqlite_migrations(db)


def _es_proceso_servidor_flask():
    """
    Con debug=True el recargador ejecuta el script dos veces.
    Solo el proceso hijo (WERKZEUG_RUN_MAIN=true) debe abrir ngrok.
    Sin debug, hay un solo proceso.
    """
    if not app.debug:
        return True
    return os.environ.get("WERKZEUG_RUN_MAIN") == "true"


if __name__ == "__main__":
    url_actual = app.config.get("SERVER_BASE_URL")
    if Config.AUTO_NGROK and _es_proceso_servidor_flask():
        try:
            from services.ngrok_starter import iniciar_ngrok_y_obtener_url

            url_publica = iniciar_ngrok_y_obtener_url(puerto_http=5000)
            if url_publica:
                app.config["SERVER_BASE_URL"] = url_publica
                print("\n" + "=" * 56)
                print("  Ngrok activo — use esta URL en los teléfonos / QR:")
                print(" ", url_publica)
                print("=" * 56 + "\n")
                url_actual = url_publica
            else:
                print(
                    "\n[Aviso] No se obtuvo URL de ngrok. Compruebe que ngrok "
                    "esté instalado y en el PATH, o defina SERVER_BASE_URL con su IP local.\n"
                )
        except FileNotFoundError:
            print(
                "\n[Aviso] No se encontró el comando 'ngrok'. Instálelo o use "
                "SERVER_BASE_URL=http://SU_IP:5000 y NO_AUTO_NGROK=1\n"
            )
        except Exception as e:
            print(f"\n[Aviso] Ngrok: {e}\n")

    # Importante para usuarios sin experiencia: si cambia la URL del servidor (por ngrok),
    # los QR que ya existían deben regenerarse para apuntar a la URL correcta.
    with app.app_context():
        try:
            from models.persona import Persona
            from services.persona_service import PersonaService

            personas = Persona.query.all()
            for p in personas:
                PersonaService.generar_qr(p.uuid)
        except Exception as e:
            print(f"[Aviso] No se pudieron regenerar algunos QR: {e}")

    app.run(host="0.0.0.0", port=5000, debug=True)
