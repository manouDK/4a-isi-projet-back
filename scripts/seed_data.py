
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "db" / "pol_eat_heck.db"

connection = sqlite3.connect(DB_PATH)
connection.execute("PRAGMA foreign_keys = ON")

try:
    cursor = connection.cursor()

    # Produits fictifs
    products = [
        ("P1", 350, "Sandwich jambon", 20, 1),
        ("P2", 250, "Salade verte", 15, 1),
        ("P3", 150, "Eau minérale", 30, 1),
        ("P4", 200, "Fruit de saison", 25, 1),
        ("P5", 400, "Sandwich poulet", 10, 1),
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO product
        (id_product, price, name, stock, availability)
        VALUES (?, ?, ?, ?, ?)
    """, products)

    # Menus fictifs
    menus = [
        ("M1", 650, "Menu classique", 1, None, None),
        ("M2", 750, "Menu complet", 1, None, None),
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO menu
        (id_menu, price, name, availability, start_date, end_date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, menus)

    # Composition des menus
    associations = [
        ("P1", "M1", 1),
        ("P3", "M1", 1),
        ("P5", "M2", 1),
        ("P2", "M2", 1),
        ("P3", "M2", 1),
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO menu_product
        (id_product, id_menu, quantity)
        VALUES (?, ?, ?)
    """, associations)

    # Jour de fermeture fictif
    cursor.execute("""
        INSERT OR IGNORE INTO closure
        (id_closure, closure_date, reason)
        VALUES (?, ?, ?)
    """, ("C1", "2026-12-10", "Fermeture exceptionnelle"))

    connection.commit()

    print("Données fictives ajoutées avec succès !")

finally:
    connection.close()
