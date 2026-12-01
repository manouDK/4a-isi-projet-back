
import sqlite3
from pathlib import Path

from sqlmodel import Session, create_engine
from sqlalchemy import event


BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR / "db"
SCHEMA_PATH = DB_DIR / "schema.sql"
DATABASE_PATH = DB_DIR / "pol_eat_heck.db"


# Initialisation de la base
def init_db():

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(
            f"Fichier schema.sql introuvable : {SCHEMA_PATH}"
        )

    sql_script = SCHEMA_PATH.read_text(encoding="utf-8")

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=30
    )

    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 30000")
        connection.executescript(sql_script)
        connection.commit()

        print("Base de données initialisée avec succès !")

    finally:
        connection.close()


# Connexion SQLite
DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"

engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False,
        "timeout": 30
    }
)


# Configuration SQLite
@event.listens_for(engine, "connect")
def configure_sqlite(connection, record):

    cursor = connection.cursor()

    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.execute("PRAGMA busy_timeout = 30000")

    cursor.close()


# Gestion des sessions
def get_session():

    with Session(engine) as session:
        yield session
