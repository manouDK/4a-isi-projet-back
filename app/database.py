
import sqlite3
from pathlib import Path

from sqlmodel import Session, create_engine
from sqlalchemy import event


# ==================================================
# 1. CHEMINS DES FICHIERS
# ==================================================

# Chemin de la racine du projet
BASE_DIR = Path(__file__).resolve().parent.parent

# Chemin du dossier contenant la base SQLite
DB_DIR = BASE_DIR / "db"

# Chemin du fichier SQL contenant la structure des tables
SCHEMA_PATH = DB_DIR / "schema.sql"

# Chemin du fichier de base de données
DATABASE_PATH = DB_DIR / "pol_eat_heck.db"


# ==================================================
# 2. INITIALISATION DE LA BASE DE DONNÉES
# ==================================================

def init_db():
    """
    Crée les tables SQLite à partir du fichier schema.sql.
    """

    # Vérifier que schema.sql existe
    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(
            f"Fichier schema.sql introuvable : {SCHEMA_PATH}"
        )

    # Lire le fichier SQL
    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        sql_script = file.read()

    # Créer une connexion SQLite
    connection = sqlite3.connect(DATABASE_PATH)

    try:
        # Activer les clés étrangères
        connection.execute("PRAGMA foreign_keys = ON")

        # Exécuter le schéma SQL
        connection.executescript(sql_script)

        # Valider les modifications
        connection.commit()

        print("Base de données initialisée avec succès !")

    finally:
        # Fermer la connexion
        connection.close()



# 3. CONNEXION AVEC SQLMODEL


# URL de connexion à SQLite
DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"

# Création du moteur de connexion
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)


# ==================================================
# 4. ACTIVATION DES CLÉS ÉTRANGÈRES
# ==================================================

@event.listens_for(engine, "connect")
def enable_foreign_keys(connection, record):
    cursor = connection.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.close()


# ==================================================
# 5. GESTION DES SESSIONS
# ==================================================

def get_session():
    """
    Fournit une session SQLModel aux routes FastAPI.
    """

    with Session(engine) as session:
        yield session
