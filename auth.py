"""
auth.py
Gestion de l'inscription, de la connexion et du hachage des mots de passe.
"""

import hashlib
import os
import sqlite3
from datetime import datetime

from database import get_connection


def hash_password(password: str) -> str:
    """Hache le mot de passe avec un sel aléatoire (PBKDF2-HMAC-SHA256)."""
    salt = os.urandom(16)
    pwd_hash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return salt.hex() + ":" + pwd_hash.hex()


def verify_password(password: str, stored_hash: str) -> bool:
    """Vérifie un mot de passe par rapport au hash stocké."""
    try:
        salt_hex, hash_hex = stored_hash.split(":")
    except ValueError:
        return False
    salt = bytes.fromhex(salt_hex)
    pwd_hash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return pwd_hash.hex() == hash_hex


def username_exists(username: str) -> bool:
    conn = get_connection()
    row = conn.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return row is not None


def register_user(nom_complet, username, password, universite, annee_etude, groupe):
    """Crée un nouvel utilisateur. Retourne (succès: bool, message: str)."""
    nom_complet = nom_complet.strip()
    username = username.strip().lower()

    if not nom_complet or not username or not password:
        return False, "Veuillez remplir tous les champs obligatoires."
    if len(password) < 4:
        return False, "Le mot de passe doit contenir au moins 4 caractères."
    if username_exists(username):
        return False, "Ce nom d'utilisateur existe déjà. Veuillez en choisir un autre."

    conn = get_connection()
    try:
        conn.execute(
            """INSERT INTO users
            (nom_complet, username, password_hash, universite, annee_etude, groupe, xp, serie_actuelle,
             derniere_activite, date_creation)
            VALUES (?, ?, ?, ?, ?, ?, 0, 0, NULL, ?)""",
            (
                nom_complet, username, hash_password(password), universite.strip(),
                annee_etude, groupe.strip(), datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )
        conn.commit()
        return True, "Compte créé avec succès ! Vous pouvez maintenant vous connecter."
    except sqlite3.IntegrityError:
        return False, "Ce nom d'utilisateur existe déjà. Veuillez en choisir un autre."
    finally:
        conn.close()


def login_user(username, password):
    """Vérifie les identifiants. Retourne l'utilisateur (dict) ou None."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM users WHERE username = ?", (username.strip().lower(),)
    ).fetchone()
    conn.close()
    if row is None:
        return None
    if verify_password(password, row["password_hash"]):
        return dict(row)
    return None


def get_user_by_id(user_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None
