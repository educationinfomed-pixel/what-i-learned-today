"""
models.py
Couche d'accès aux données : apprentissages, communauté, classement, compétences,
questions, badges et statistiques.
"""

from datetime import datetime, timedelta
from database import get_connection, ANNEES_ETUDE


# ---------------------------------------------------------------------------
# APPRENTISSAGES
# ---------------------------------------------------------------------------

def create_learning(user_id, service, type_apprentissage, titre, contenu, non_compris,
                     source, difficulte, tags, cas_clinique_data=None):
    conn = get_connection()
    c = conn.cursor()
    data = cas_clinique_data or {}
    c.execute(
        """INSERT INTO learnings
        (user_id, service, type_apprentissage, titre, contenu, non_compris, source, difficulte, tags,
         date_creation, tranche_age, sexe, motif_consultation, histoire_clinique, signes_cliniques,
         examens_complementaires, diagnostic, confidentialite_confirmee)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            user_id, service, type_apprentissage, titre, contenu, non_compris, source, difficulte, tags,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            data.get("tranche_age"), data.get("sexe"), data.get("motif_consultation"),
            data.get("histoire_clinique"), data.get("signes_cliniques"),
            data.get("examens_complementaires"), data.get("diagnostic"),
            1 if data.get("confidentialite_confirmee") else 0,
        ),
    )
    conn.commit()
    learning_id = c.lastrowid
    conn.close()
    return learning_id


def update_learning(learning_id, **kwargs):
    if not kwargs:
        return
    conn = get_connection()
    champs = ", ".join(f"{k} = ?" for k in kwargs)
    valeurs = list(kwargs.values()) + [learning_id]
    conn.execute(f"UPDATE learnings SET {champs} WHERE id = ?", valeurs)
    conn.commit()
    conn.close()


def delete_learning(learning_id, user_id):
    conn = get_connection()
    conn.execute("DELETE FROM learnings WHERE id = ? AND user_id = ?", (learning_id, user_id))
    conn.commit()
    conn.close()


def get_learning(learning_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM learnings WHERE id = ?", (learning_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_learnings(user_id, service=None, type_apprentissage=None, recherche=None, tri="recent"):
    conn = get_connection()
    query = "SELECT * FROM learnings WHERE user_id = ?"
    params = [user_id]
    if service and service != "Tous":
        query += " AND service = ?"
        params.append(service)
    if type_apprentissage and type_apprentissage != "Tous":
        query += " AND type_apprentissage = ?"
        params.append(type_apprentissage)
    if recherche:
        query += " AND (titre LIKE ? OR contenu LIKE ? OR tags LIKE ?)"
        like = f"%{recherche}%"
        params.extend([like, like, like])
    query += " ORDER BY date_creation " + ("ASC" if tri == "ancien" else "DESC")
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_community_feed(limit=50):
    """Retourne les publications récentes de tous les étudiants, avec infos auteur."""
    conn = get_connection()
    rows = conn.execute(
        """SELECT l.*, u.nom_complet, u.annee_etude, u.username
           FROM learnings l JOIN users u ON u.id = l.user_id
           ORDER BY l.date_creation DESC LIMIT ?""",
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_recent_learnings_excluding(user_id, limit=5):
    conn = get_connection()
    rows = conn.execute(
        """SELECT l.*, u.nom_complet FROM learnings l JOIN users u ON u.id = l.user_id
           WHERE l.user_id != ? ORDER BY l.date_creation DESC LIMIT ?""",
        (user_id, limit),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# LIKES / COMMENTAIRES / SIGNETS
# ---------------------------------------------------------------------------

def toggle_like(learning_id, user_id):
    """Ajoute ou retire un like. Retourne (liked: bool, nombre_likes: int)."""
    conn = get_connection()
    c = conn.cursor()
    existing = c.execute(
        "SELECT id FROM likes WHERE learning_id = ? AND user_id = ?", (learning_id, user_id)
    ).fetchone()
    if existing:
        c.execute("DELETE FROM likes WHERE id = ?", (existing["id"],))
        liked = False
    else:
        c.execute(
            "INSERT INTO likes (learning_id, user_id, date_creation) VALUES (?, ?, ?)",
            (learning_id, user_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        liked = True
    conn.commit()
    count = c.execute("SELECT COUNT(*) AS n FROM likes WHERE learning_id = ?", (learning_id,)).fetchone()["n"]
    conn.close()
    return liked, count


def count_likes(learning_id):
    conn = get_connection()
    n = conn.execute("SELECT COUNT(*) AS n FROM likes WHERE learning_id = ?", (learning_id,)).fetchone()["n"]
    conn.close()
    return n


def get_learning_owner(learning_id):
    conn = get_connection()
    row = conn.execute("SELECT user_id FROM learnings WHERE id = ?", (learning_id,)).fetchone()
    conn.close()
    return row["user_id"] if row else None


def add_comment(learning_id, user_id, contenu):
    conn = get_connection()
    conn.execute(
        "INSERT INTO comments (learning_id, user_id, contenu, date_creation) VALUES (?, ?, ?, ?)",
        (learning_id, user_id, contenu, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


def delete_comment(comment_id, user_id):
    conn = get_connection()
    conn.execute("DELETE FROM comments WHERE id = ? AND user_id = ?", (comment_id, user_id))
    conn.commit()
    conn.close()


def get_comments(learning_id):
    conn = get_connection()
    rows = conn.execute(
        """SELECT c.*, u.nom_complet FROM comments c JOIN users u ON u.id = c.user_id
           WHERE c.learning_id = ? ORDER BY c.date_creation ASC""",
        (learning_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def toggle_bookmark(learning_id, user_id):
    conn = get_connection()
    c = conn.cursor()
    existing = c.execute(
        "SELECT id FROM bookmarks WHERE learning_id = ? AND user_id = ?", (learning_id, user_id)
    ).fetchone()
    if existing:
        c.execute("DELETE FROM bookmarks WHERE id = ?", (existing["id"],))
        saved = False
    else:
        c.execute(
            "INSERT INTO bookmarks (learning_id, user_id, date_creation) VALUES (?, ?, ?)",
            (learning_id, user_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        saved = True
    conn.commit()
    conn.close()
    return saved


def is_bookmarked(learning_id, user_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT id FROM bookmarks WHERE learning_id = ? AND user_id = ?", (learning_id, user_id)
    ).fetchone()
    conn.close()
    return row is not None


def is_liked(learning_id, user_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT id FROM likes WHERE learning_id = ? AND user_id = ?", (learning_id, user_id)
    ).fetchone()
    conn.close()
    return row is not None


# ---------------------------------------------------------------------------
# CLASSEMENT
# ---------------------------------------------------------------------------

def get_leaderboard(periode="depuis_toujours", annee=None):
    """periode: 'semaine', 'mois', 'depuis_toujours'. annee: filtre optionnel sur annee_etude."""
    conn = get_connection()

    if periode == "depuis_toujours":
        query = "SELECT id, nom_complet, username, annee_etude, xp FROM users"
        params = []
        if annee and annee != "Toutes les années":
            query += " WHERE annee_etude = ?"
            params.append(annee)
        query += " ORDER BY xp DESC"
        rows = conn.execute(query, params).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    jours = 7 if periode == "semaine" else 30
    date_limite = (datetime.now() - timedelta(days=jours)).strftime("%Y-%m-%d %H:%M:%S")
    query = """
        SELECT u.id, u.nom_complet, u.username, u.annee_etude,
               COALESCE(SUM(x.montant), 0) AS xp
        FROM users u
        LEFT JOIN xp_transactions x ON x.user_id = u.id AND x.date_creation >= ?
    """
    params = [date_limite]
    if annee and annee != "Toutes les années":
        query += " WHERE u.annee_etude = ? "
        params.append(annee)
    query += " GROUP BY u.id ORDER BY xp DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_user_rank(user_id, periode="depuis_toujours", annee=None):
    board = get_leaderboard(periode, annee)
    for i, u in enumerate(board, start=1):
        if u["id"] == user_id:
            return i, len(board)
    return None, len(board)


# ---------------------------------------------------------------------------
# COMPÉTENCES CLINIQUES
# ---------------------------------------------------------------------------

def get_skills_with_status(user_id):
    conn = get_connection()
    rows = conn.execute(
        """SELECT s.id, s.categorie, s.nom, COALESCE(us.statut, 'Non commencé') AS statut
           FROM skills s
           LEFT JOIN user_skills us ON us.skill_id = s.id AND us.user_id = ?
           ORDER BY s.categorie, s.id""",
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def set_skill_status(user_id, skill_id, statut):
    conn = get_connection()
    conn.execute(
        """INSERT INTO user_skills (user_id, skill_id, statut, date_maj)
           VALUES (?, ?, ?, ?)
           ON CONFLICT(user_id, skill_id) DO UPDATE SET statut = excluded.statut, date_maj = excluded.date_maj""",
        (user_id, skill_id, statut, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# DÉFI DU JOUR / QUESTIONS
# ---------------------------------------------------------------------------

def get_daily_questions(user_id, n=5):
    """Sélectionne n questions déterministes pour la journée, en évitant si possible
    les questions déjà répondues aujourd'hui."""
    conn = get_connection()
    today = datetime.now().strftime("%Y-%m-%d")
    deja_repondues = conn.execute(
        "SELECT question_id FROM answers WHERE user_id = ? AND date(date_creation) = ?",
        (user_id, today),
    ).fetchall()
    ids_faits = {r["question_id"] for r in deja_repondues}

    all_questions = conn.execute("SELECT * FROM questions").fetchall()
    conn.close()
    all_questions = [dict(q) for q in all_questions]

    restantes = [q for q in all_questions if q["id"] not in ids_faits]
    pool = restantes if len(restantes) >= n else all_questions

    import random
    seed = int(today.replace("-", "")) + user_id
    rng = random.Random(seed)
    return rng.sample(pool, min(n, len(pool)))


def has_answered_today(user_id, question_id):
    conn = get_connection()
    today = datetime.now().strftime("%Y-%m-%d")
    row = conn.execute(
        "SELECT id FROM answers WHERE user_id = ? AND question_id = ? AND date(date_creation) = ?",
        (user_id, question_id, today),
    ).fetchone()
    conn.close()
    return row is not None


def record_answer(user_id, question_id, reponse_donnee, correcte):
    conn = get_connection()
    conn.execute(
        """INSERT INTO answers (user_id, question_id, reponse_donnee, correcte, date_creation)
           VALUES (?, ?, ?, ?, ?)""",
        (user_id, question_id, reponse_donnee, 1 if correcte else 0,
         datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


def get_challenge_progress_today(user_id):
    conn = get_connection()
    today = datetime.now().strftime("%Y-%m-%d")
    rows = conn.execute(
        "SELECT * FROM answers WHERE user_id = ? AND date(date_creation) = ?", (user_id, today)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# BADGES
# ---------------------------------------------------------------------------

def get_all_badges_with_status(user_id):
    conn = get_connection()
    rows = conn.execute(
        """SELECT b.*, ub.date_obtention
           FROM badges b
           LEFT JOIN user_badges ub ON ub.badge_id = b.id AND ub.user_id = ?
           ORDER BY b.id""",
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# BASE DE CONNAISSANCES
# ---------------------------------------------------------------------------

def search_knowledge_base(recherche=None, service=None):
    conn = get_connection()
    query = """SELECT l.*, u.nom_complet, u.annee_etude FROM learnings l
               JOIN users u ON u.id = l.user_id WHERE 1=1"""
    params = []
    if service and service != "Toutes":
        query += " AND l.service = ?"
        params.append(service)
    if recherche:
        query += " AND (l.titre LIKE ? OR l.contenu LIKE ? OR l.tags LIKE ?)"
        like = f"%{recherche}%"
        params.extend([like, like, like])
    query += " ORDER BY l.date_creation DESC LIMIT 100"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# STATISTIQUES
# ---------------------------------------------------------------------------

def get_user_stats(user_id):
    conn = get_connection()
    c = conn.cursor()

    total = c.execute("SELECT COUNT(*) AS n FROM learnings WHERE user_id = ?", (user_id,)).fetchone()["n"]

    par_type = c.execute(
        """SELECT type_apprentissage, COUNT(*) AS n FROM learnings
           WHERE user_id = ? GROUP BY type_apprentissage ORDER BY n DESC""",
        (user_id,),
    ).fetchall()

    par_service = c.execute(
        """SELECT service, COUNT(*) AS n FROM learnings
           WHERE user_id = ? GROUP BY service ORDER BY n DESC""",
        (user_id,),
    ).fetchall()

    conn.close()

    par_type = [dict(r) for r in par_type]
    par_service = [dict(r) for r in par_service]

    service_frequent = par_service[0]["service"] if par_service else "Aucun"
    type_prefere = par_type[0]["type_apprentissage"] if par_type else "Aucun"

    return {
        "total": total,
        "par_type": par_type,
        "par_service": par_service,
        "service_frequent": service_frequent,
        "type_prefere": type_prefere,
    }
