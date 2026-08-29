"""
utils.py
Fonctions utilitaires : série quotidienne, attribution des badges, mise en forme.
"""

from datetime import datetime, timedelta
from database import get_connection


def update_streak(user_id: int):
    """Met à jour la série quotidienne d'un utilisateur lorsqu'il ajoute un apprentissage."""
    conn = get_connection()
    row = conn.execute(
        "SELECT serie_actuelle, derniere_activite FROM users WHERE id = ?", (user_id,)
    ).fetchone()

    today = datetime.now().date()
    serie = row["serie_actuelle"] or 0
    derniere = row["derniere_activite"]

    if derniere:
        derniere_date = datetime.strptime(derniere, "%Y-%m-%d").date()
        diff = (today - derniere_date).days
        if diff == 0:
            pass  # déjà actif aujourd'hui, série inchangée
        elif diff == 1:
            serie += 1
        else:
            serie = 1
    else:
        serie = 1

    conn.execute(
        "UPDATE users SET serie_actuelle = ?, derniere_activite = ? WHERE id = ?",
        (serie, today.strftime("%Y-%m-%d"), user_id),
    )
    conn.commit()
    conn.close()
    return serie


def check_and_award_badges(user_id: int):
    """Vérifie les conditions et attribue automatiquement les badges mérités."""
    conn = get_connection()
    c = conn.cursor()

    user = c.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    nb_apprentissages = c.execute(
        "SELECT COUNT(*) AS n FROM learnings WHERE user_id = ?", (user_id,)
    ).fetchone()["n"]
    nb_cas_cliniques = c.execute(
        "SELECT COUNT(*) AS n FROM learnings WHERE user_id = ? AND type_apprentissage = 'Cas clinique'",
        (user_id,),
    ).fetchone()["n"]
    nb_bonnes_reponses = c.execute(
        "SELECT COUNT(*) AS n FROM answers WHERE user_id = ? AND correcte = 1", (user_id,)
    ).fetchone()["n"]
    nb_commentaires = c.execute(
        "SELECT COUNT(*) AS n FROM comments WHERE user_id = ?", (user_id,)
    ).fetchone()["n"]
    serie = user["serie_actuelle"] or 0

    def deja_obtenu(code):
        r = c.execute(
            """SELECT ub.id FROM user_badges ub
               JOIN badges b ON b.id = ub.badge_id
               WHERE ub.user_id = ? AND b.code = ?""",
            (user_id, code),
        ).fetchone()
        return r is not None

    def attribuer(code):
        if deja_obtenu(code):
            return
        badge = c.execute("SELECT id FROM badges WHERE code = ?", (code,)).fetchone()
        if badge:
            c.execute(
                "INSERT INTO user_badges (user_id, badge_id, date_obtention) VALUES (?, ?, ?)",
                (user_id, badge["id"], datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            )

    if nb_apprentissages >= 1:
        attribuer("premier_apprentissage")
    if nb_cas_cliniques >= 25:
        attribuer("explorateur_clinique")
    if nb_bonnes_reponses >= 100:
        attribuer("chasseur_connaissances")
    if serie >= 7:
        attribuer("serie_7")
    if serie >= 30:
        attribuer("serie_30")
    if nb_commentaires >= 20:
        attribuer("etudiant_solidaire")
    if nb_apprentissages >= 100:
        attribuer("grand_contributeur")

    conn.commit()
    conn.close()


def format_date_fr(date_str: str) -> str:
    """Formate une date SQL (YYYY-MM-DD ...) en format français lisible."""
    mois_fr = [
        "janvier", "février", "mars", "avril", "mai", "juin",
        "juillet", "août", "septembre", "octobre", "novembre", "décembre",
    ]
    try:
        dt = datetime.strptime(date_str[:10], "%Y-%m-%d")
        return f"{dt.day} {mois_fr[dt.month - 1]} {dt.year}"
    except (ValueError, TypeError):
        return date_str or ""


def clinical_progress_percent(user_id: int) -> int:
    """Calcule le pourcentage de progression clinique (moyenne pondérée des statuts)."""
    conn = get_connection()
    rows = conn.execute("SELECT id FROM skills").fetchall()
    total = len(rows)
    if total == 0:
        conn.close()
        return 0

    poids = {"Non commencé": 0, "Observée": 0.33, "Réalisée": 0.66, "Maîtrisée": 1.0}
    user_skills = conn.execute(
        "SELECT skill_id, statut FROM user_skills WHERE user_id = ?", (user_id,)
    ).fetchall()
    conn.close()

    score = sum(poids.get(us["statut"], 0) for us in user_skills)
    return round((score / total) * 100)
