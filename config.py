import os


class Config:
    SQLALCHEMY_DATABASE_URI = "sqlite:///iglesia.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.environ.get("SECRET_KEY", "cambiar-en-produccion")

    # URL base del servidor para los códigos QR (misma red Wi‑Fi).
    # Ejemplo: "http://192.168.1.50:5000" (sin barra final).
    # En la PC servidor, ejecute "ipconfig" y use su IPv4.
    SERVER_BASE_URL = os.environ.get("SERVER_BASE_URL", "http://127.0.0.1:5000").rstrip("/")

    # Por defecto, al ejecutar App.py se intenta ngrok y se usa su URL para los QR.
    # Desactive con la variable de entorno: NO_AUTO_NGROK=1
    AUTO_NGROK = os.environ.get("NO_AUTO_NGROK", "").lower() not in ("1", "true", "yes")

    # Contraseña admin (quemada) para proteger pantallas web.
    # Solo el encargado debe conocer esta clave.
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "cambiar-en-produccion")