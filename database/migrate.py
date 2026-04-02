"""Migraciones ligeras para SQLite (añadir columnas sin Flask-Migrate)."""
from sqlalchemy import text


def _column_exists(conn, table, column):
    r = conn.execute(text(f"PRAGMA table_info({table})"))
    return any(row[1] == column for row in r.fetchall())


def run_sqlite_migrations(db):
    """Añade columnas nuevas si faltan."""
    with db.engine.begin() as conn:
        if not _column_exists(conn, "persona", "cedula"):
            conn.execute(text("ALTER TABLE persona ADD COLUMN cedula VARCHAR(20)"))
        if not _column_exists(conn, "persona", "fecha_nacimiento"):
            conn.execute(text("ALTER TABLE persona ADD COLUMN fecha_nacimiento DATE"))
        if not _column_exists(conn, "persona", "rol"):
            conn.execute(text("ALTER TABLE persona ADD COLUMN rol VARCHAR(20) DEFAULT 'asistente'"))
        if not _column_exists(conn, "persona", "ultimo_registro_asistencia"):
            conn.execute(text("ALTER TABLE persona ADD COLUMN ultimo_registro_asistencia DATETIME"))
        if not _column_exists(conn, "culto", "titulo"):
            conn.execute(text("ALTER TABLE culto ADD COLUMN titulo VARCHAR(200)"))
