# Sistema de Asistencia — Iglesia Monte los Olivos

Aplicación web desarrollada con **Flask** para gestionar el registro de asistencia a cultos mediante **códigos QR** personalizados por miembro.

## Funcionalidades

- Registro de personas miembros con generación automática de código QR individual.
- Creación y gestión de cultos (eventos).
- Escáner QR desde el navegador del celular para registrar asistencia en tiempo real.
- Dashboard con estadísticas de asistencia.
- Generación de reportes en **PDF** por culto.
- Soporte para acceso desde la red local (Wi-Fi) y exposición pública mediante **ngrok**.
- Panel de administración protegido por contraseña.

## Tecnologías

| Capa | Tecnología |
|------|-----------|
| Backend | Python 3.11 · Flask · SQLAlchemy |
| Base de datos | SQLite |
| QR | `qrcode` + Pillow |
| Reportes | ReportLab |
| Frontend | HTML5 · CSS3 · JavaScript (vanilla) |
| Túnel público | ngrok (opcional) |

## Requisitos previos

- Python 3.11 o superior
- (Opcional) [ngrok](https://ngrok.com/) instalado y en el PATH

## Instalación y ejecución

```bash
# 1. Clonar el repositorio
git clone https://github.com/tu-usuario/iglesia-monte-los-olivos.git
cd iglesia-monte-los-olivos

# 2. Crear entorno virtual e instalar dependencias
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux / macOS
pip install -r requirements.txt

# 3. Configurar variables de entorno
copy .env.example .env
# Editar .env con tu SECRET_KEY y ADMIN_PASSWORD

# 4. Iniciar el servidor
python App.py
```

También puedes usar los scripts incluidos:

- `start_server.bat` — inicia con ngrok automático (acceso desde celulares fuera de la red).
- `start_server_local.bat` — inicia en modo red local (pide la IP del servidor).

## Variables de entorno

Copia `.env.example` a `.env` y completa los valores. **Nunca subas `.env` a GitHub.**

| Variable | Descripción |
|----------|-------------|
| `SECRET_KEY` | Clave secreta de Flask para sesiones |
| `ADMIN_PASSWORD` | Contraseña del panel de administración |
| `SERVER_BASE_URL` | URL base usada para los QR (por defecto `http://127.0.0.1:5000`) |
| `NO_AUTO_NGROK` | Poner `1` para deshabilitar ngrok automático |

## Estructura del proyecto

```
├── App.py                  # Punto de entrada
├── config.py               # Configuración de la app
├── requirements.txt
├── database/
│   ├── db.py               # Instancia SQLAlchemy
│   └── migrate.py          # Migraciones SQLite
├── models/                 # Modelos ORM
├── routes/                 # Blueprints de Flask
├── services/               # Lógica de negocio
├── static/
│   ├── qrs/                # QRs generados (ignorados en git)
│   └── reportes/           # PDFs generados (ignorados en git)
└── templates/              # Vistas HTML (Jinja2)
```

## Licencia

Proyecto académico de uso libre.
