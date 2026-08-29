"""
xp.py
Module indépendant du système de points d'expérience (XP).
Centralise tous les montants XP afin de pouvoir les modifier facilement.
"""

from datetime import datetime
from database import get_connection

# Barème des points XP
XP_AJOUTER_APPRENTISSAGE = 10
XP_AJOUTER_CAS_CLINIQUE = 20
XP_COMMENTAIRE = 5
XP_RECEVOIR_LIKE = 2
XP_DEFI_REUSSI = 15


def add_xp(user_id: int, montant: int, raison: str):
    """Ajoute (ou retire) des points XP à un utilisateur et journalise la transaction."""
    conn = get_connection()
    conn.execute("UPDATE users SET xp = xp + ? WHERE id = ?", (montant, user_id))
    conn.execute(
        "INSERT INTO xp_transactions (user_id, montant, raison, date_creation) VALUES (?, ?, ?, ?)",
        (user_id, montant, raison, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


def xp_for_learning(type_apprentissage: str) -> int:
    """Retourne le nombre de XP à attribuer selon le type d'apprentissage."""
    if type_apprentissage == "Cas clinique":
        return XP_AJOUTER_CAS_CLINIQUE
    return XP_AJOUTER_APPRENTISSAGE


def has_already_liked(learning_id: int, user_id: int) -> bool:
    conn = get_connection()
    row = conn.execute(
        "SELECT id FROM likes WHERE learning_id = ? AND user_id = ?", (learning_id, user_id)
    ).fetchone()
    conn.close()
    return row is not None


def get_user_xp(user_id: int) -> int:
    conn = get_connection()
    row = conn.execute("SELECT xp FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return row["xp"] if row else 0
