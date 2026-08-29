"""
database.py
Gestion de la connexion SQLite, création du schéma et données de démonstration.
"""

import sqlite3
import os
from datetime import datetime, timedelta

DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database")
DB_PATH = os.path.join(DB_DIR, "learning.db")

ANNEES_ETUDE = [
    "1re année médecine",
    "2e année médecine",
    "3e année médecine",
    "4e année médecine",
    "5e année médecine",
    "6e année médecine",
]

SERVICES = [
    "Médecine interne", "Chirurgie", "Pédiatrie", "Cardiologie", "Neurologie",
    "Urgences", "Gynécologie", "Orthopédie", "Dermatologie", "Psychiatrie",
    "Radiologie", "Autre",
]

TYPES_APPRENTISSAGE = [
    "Cas clinique", "Compétence clinique", "Examen clinique", "Médicament",
    "Exploration complémentaire", "Anatomie", "Physiologie", "Pathologie", "Autre",
]

SOURCES = [
    "Enseignant", "Résident", "Médecin", "Hôpital", "Livre", "Cours",
    "Observation personnelle", "Autre",
]

DIFFICULTES = ["Facile", "Moyenne", "Difficile"]


def get_connection():
    """Retourne une connexion SQLite avec les clés étrangères activées."""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Crée toutes les tables si elles n'existent pas déjà."""
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nom_complet TEXT NOT NULL,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        universite TEXT,
        annee_etude TEXT NOT NULL,
        groupe TEXT,
        xp INTEGER DEFAULT 0,
        serie_actuelle INTEGER DEFAULT 0,
        derniere_activite TEXT,
        date_creation TEXT NOT NULL
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS learnings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        service TEXT NOT NULL,
        type_apprentissage TEXT NOT NULL,
        titre TEXT NOT NULL,
        contenu TEXT NOT NULL,
        non_compris TEXT,
        source TEXT,
        difficulte TEXT,
        tags TEXT,
        date_creation TEXT NOT NULL,
        tranche_age TEXT,
        sexe TEXT,
        motif_consultation TEXT,
        histoire_clinique TEXT,
        signes_cliniques TEXT,
        examens_complementaires TEXT,
        diagnostic TEXT,
        confidentialite_confirmee INTEGER DEFAULT 0,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS likes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        learning_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        date_creation TEXT NOT NULL,
        UNIQUE(learning_id, user_id),
        FOREIGN KEY (learning_id) REFERENCES learnings(id) ON DELETE CASCADE,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS comments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        learning_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        contenu TEXT NOT NULL,
        date_creation TEXT NOT NULL,
        FOREIGN KEY (learning_id) REFERENCES learnings(id) ON DELETE CASCADE,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS bookmarks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        learning_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        date_creation TEXT NOT NULL,
        UNIQUE(learning_id, user_id),
        FOREIGN KEY (learning_id) REFERENCES learnings(id) ON DELETE CASCADE,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS skills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        categorie TEXT NOT NULL,
        nom TEXT NOT NULL UNIQUE
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS user_skills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        skill_id INTEGER NOT NULL,
        statut TEXT DEFAULT 'Non commencé',
        date_maj TEXT,
        UNIQUE(user_id, skill_id),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        categorie TEXT NOT NULL,
        question TEXT NOT NULL,
        option_a TEXT NOT NULL,
        option_b TEXT NOT NULL,
        option_c TEXT NOT NULL,
        option_d TEXT NOT NULL,
        bonne_reponse TEXT NOT NULL,
        explication TEXT NOT NULL
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS answers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        question_id INTEGER NOT NULL,
        reponse_donnee TEXT NOT NULL,
        correcte INTEGER NOT NULL,
        date_creation TEXT NOT NULL,
        UNIQUE(user_id, question_id, date_creation),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS badges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT UNIQUE NOT NULL,
        nom TEXT NOT NULL,
        description TEXT NOT NULL,
        icone TEXT NOT NULL
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS user_badges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        badge_id INTEGER NOT NULL,
        date_obtention TEXT NOT NULL,
        UNIQUE(user_id, badge_id),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (badge_id) REFERENCES badges(id) ON DELETE CASCADE
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS xp_transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        montant INTEGER NOT NULL,
        raison TEXT NOT NULL,
        date_creation TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)

    # Index utiles
    c.execute("CREATE INDEX IF NOT EXISTS idx_learnings_user ON learnings(user_id)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_learnings_service ON learnings(service)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_likes_learning ON likes(learning_id)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_comments_learning ON comments(learning_id)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_xp_user ON xp_transactions(user_id)")

    conn.commit()
    conn.close()

    _init_skills()
    _init_badges()
    _init_questions()


def _init_skills():
    conn = get_connection()
    c = conn.cursor()
    existing = c.execute("SELECT COUNT(*) FROM skills").fetchone()[0]
    if existing == 0:
        skills = [
            ("Interrogatoire", "Interrogatoire général"),
            ("Interrogatoire", "Interrogatoire cardiovasculaire"),
            ("Interrogatoire", "Interrogatoire respiratoire"),
            ("Interrogatoire", "Interrogatoire neurologique"),
            ("Examen clinique", "Examen cardiovasculaire"),
            ("Examen clinique", "Examen respiratoire"),
            ("Examen clinique", "Examen abdominal"),
            ("Examen clinique", "Examen neurologique"),
            ("Gestes / techniques", "Mesure de la pression artérielle"),
            ("Gestes / techniques", "Réalisation d'un ECG"),
            ("Gestes / techniques", "Prélèvement sanguin"),
            ("Gestes / techniques", "Observation d'une voie veineuse"),
        ]
        c.executemany("INSERT INTO skills (categorie, nom) VALUES (?, ?)", skills)
        conn.commit()
    conn.close()


def _init_badges():
    conn = get_connection()
    c = conn.cursor()
    existing = c.execute("SELECT COUNT(*) FROM badges").fetchone()[0]
    if existing == 0:
        badges = [
            ("premier_apprentissage", "Premier apprentissage", "Ajouter son premier apprentissage.", "🏅"),
            ("explorateur_clinique", "Explorateur clinique", "Ajouter 25 cas cliniques.", "🩺"),
            ("chasseur_connaissances", "Chasseur de connaissances", "Réussir 100 questions.", "🧠"),
            ("serie_7", "Série de 7 jours", "Apprendre pendant 7 jours consécutifs.", "🔥"),
            ("serie_30", "Série de 30 jours", "Apprendre pendant 30 jours consécutifs.", "🔥"),
            ("etudiant_solidaire", "Étudiant solidaire", "Aider 20 collègues avec des commentaires.", "🤝"),
            ("grand_contributeur", "Grand contributeur", "Ajouter 100 apprentissages.", "📚"),
            ("meilleur_stagiaire", "Meilleur stagiaire", "Obtenir la première place du classement hebdomadaire.", "🏆"),
        ]
        c.executemany(
            "INSERT INTO badges (code, nom, description, icone) VALUES (?, ?, ?, ?)", badges
        )
        conn.commit()
    conn.close()


def _init_questions():
    conn = get_connection()
    c = conn.cursor()
    existing = c.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    if existing == 0:
        questions = [
            ("Physiologie", "Quel signe est particulièrement évocateur d'une insuffisance cardiaque gauche ?",
             "Ascite", "Orthopnée", "Hépatomégalie", "Œdèmes périphériques", "B",
             "L'orthopnée (dyspnée en position couchée) traduit la congestion pulmonaire liée à l'insuffisance cardiaque gauche."),
            ("Anatomie", "Combien de lobes possède le poumon droit ?",
             "2", "3", "4", "5", "B", "Le poumon droit possède 3 lobes (supérieur, moyen, inférieur), contre 2 pour le gauche."),
            ("Pathologie", "Quelle est la cause la plus fréquente de pancréatite aiguë ?",
             "Alcool", "Lithiase biliaire", "Hypertriglycéridémie", "Médicaments", "B",
             "La lithiase biliaire est la cause la plus fréquente de pancréatite aiguë, suivie de l'alcool."),
            ("Pharmacologie", "Quel est l'antidote du paracétamol en cas de surdosage ?",
             "Naloxone", "Flumazénil", "N-acétylcystéine", "Atropine", "C",
             "La N-acétylcystéine restaure les réserves de glutathion hépatique et prévient la toxicité hépatique."),
            ("Médecine clinique", "Quel examen est de première intention devant une suspicion d'embolie pulmonaire ?",
             "Radiographie thoracique", "Angioscanner thoracique", "IRM thoracique", "Échographie abdominale", "B",
             "L'angioscanner thoracique (angio-TDM) est l'examen de référence pour confirmer une embolie pulmonaire."),
            ("Physiologie", "Quelle hormone stimule la réabsorption d'eau au niveau du tube collecteur rénal ?",
             "Aldostérone", "ADH (vasopressine)", "Rénine", "Cortisol", "B",
             "L'ADH augmente la perméabilité à l'eau du tube collecteur, favorisant sa réabsorption."),
            ("Anatomie", "Quel nerf innerve le diaphragme ?",
             "Nerf vague", "Nerf phrénique", "Nerf intercostal", "Nerf accessoire", "B",
             "Le nerf phrénique, issu de C3-C4-C5, innerve le diaphragme."),
            ("Pathologie", "Quel micro-organisme est le plus souvent responsable d'une pneumonie communautaire typique ?",
             "Mycoplasma pneumoniae", "Streptococcus pneumoniae", "Legionella pneumophila", "Klebsiella pneumoniae", "B",
             "Streptococcus pneumoniae (pneumocoque) est la cause bactérienne la plus fréquente des pneumonies communautaires typiques."),
            ("Médecine clinique", "Quelle est la triade classique de la méningite ?",
             "Fièvre, toux, dyspnée", "Fièvre, céphalées, raideur de nuque", "Fièvre, douleur abdominale, vomissements", "Fièvre, éruption cutanée, arthralgies", "B",
             "La triade classique associe fièvre, céphalées et raideur de nuque (syndrome méningé)."),
            ("Pharmacologie", "Quelle classe médicamenteuse est contre-indiquée en cas d'angio-œdème sous traitement ?",
             "Bêta-bloquants", "IEC (inhibiteurs de l'enzyme de conversion)", "Statines", "Diurétiques thiazidiques", "B",
             "Les IEC peuvent provoquer un angio-œdème par accumulation de bradykinine et doivent être arrêtés définitivement."),
            ("Physiologie", "Quel est le principal site de réabsorption du sodium filtré au niveau du néphron ?",
             "Tube contourné proximal", "Anse de Henlé", "Tube contourné distal", "Tube collecteur", "A",
             "Environ 65 % du sodium filtré est réabsorbé au niveau du tube contourné proximal."),
            ("Anatomie", "Quelle artère est la plus fréquemment touchée dans l'infarctus du myocarde ?",
             "Artère circonflexe", "Artère interventriculaire antérieure (IVA)", "Artère coronaire droite", "Aorte", "B",
             "L'IVA (artère interventriculaire antérieure) est l'artère la plus fréquemment impliquée dans l'infarctus."),
            ("Pathologie", "Quel type de diabète est associé à une destruction auto-immune des cellules bêta pancréatiques ?",
             "Diabète de type 1", "Diabète de type 2", "Diabète gestationnel", "Diabète MODY", "A",
             "Le diabète de type 1 résulte d'une destruction auto-immune des cellules bêta des îlots de Langerhans."),
            ("Médecine clinique", "Quel score est utilisé pour évaluer la sévérité d'une pancréatite aiguë ?",
             "Score de Glasgow", "Score de Ranson", "Score de Child-Pugh", "Score CHA2DS2-VASc", "B",
             "Le score de Ranson (et l'Imrie/Glasgow modifié) évalue la sévérité et le pronostic d'une pancréatite aiguë."),
            ("Pharmacologie", "Quel est le mécanisme d'action des inhibiteurs de la pompe à protons (IPP) ?",
             "Blocage des récepteurs H2", "Inhibition irréversible de la H+/K+ ATPase gastrique", "Neutralisation de l'acide gastrique", "Stimulation de la motilité gastrique", "B",
             "Les IPP inhibent de façon irréversible la pompe H+/K+ ATPase des cellules pariétales gastriques."),
            ("Physiologie", "Quelle cellule sanguine est principalement impliquée dans les réactions allergiques ?",
             "Neutrophile", "Basophile", "Lymphocyte B", "Monocyte", "B",
             "Les basophiles (et mastocytes tissulaires) libèrent de l'histamine lors des réactions allergiques IgE-médiées."),
            ("Anatomie", "Quel os constitue la partie postérieure du plancher de l'orbite ?",
             "Os frontal", "Os maxillaire", "Os zygomatique", "Os sphénoïde", "B",
             "Le plancher de l'orbite est principalement formé par l'os maxillaire."),
            ("Pathologie", "Quelle est la cause la plus fréquente de cirrhose dans les pays occidentaux ?",
             "Hépatite virale B", "Consommation chronique d'alcool", "Hépatite auto-immune", "Stéatose hépatique non alcoolique", "B",
             "L'alcool reste la cause la plus fréquente de cirrhose dans les pays occidentaux, bien que la NASH progresse rapidement."),
            ("Médecine clinique", "Quel signe clinique oriente vers une appendicite aiguë ?",
             "Signe de Murphy", "Signe de McBurney", "Signe de Homans", "Signe de Chvostek", "B",
             "La douleur au point de McBurney (tiers externe de la ligne ombilico-iliaque droite) est évocatrice d'appendicite."),
            ("Pharmacologie", "Quel médicament est utilisé en première intention dans le traitement de la crise d'asthme aiguë ?",
             "Salbutamol (bêta-2 agoniste de courte durée)", "Théophylline", "Montelukast", "Corticoïdes inhalés seuls", "A",
             "Le salbutamol, bêta-2 agoniste de courte durée d'action, est le traitement de première intention de la crise d'asthme."),
        ]
        c.executemany(
            """INSERT INTO questions
            (categorie, question, option_a, option_b, option_c, option_d, bonne_reponse, explication)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            questions,
        )
        conn.commit()
    conn.close()


def seed_demo_data():
    """Crée des étudiants, apprentissages, likes, commentaires de démonstration (une seule fois)."""
    from auth import hash_password
    conn = get_connection()
    c = conn.cursor()
    existing = c.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if existing > 0:
        conn.close()
        return

    now = datetime.now()

    demo_users = [
        ("Ahmed Benali", "demo", "demo123", "Université d'Alger", "3e année médecine", "Groupe A"),
        ("Sara Amrani", "sara", "sara123", "Université d'Alger", "4e année médecine", "Groupe B"),
        ("Mohamed Cherif", "mohamed", "moh123", "Université d'Oran", "3e année médecine", "Groupe A"),
        ("Yasmine Belkacem", "yasmine", "yas123", "Université de Constantine", "5e année médecine", "Groupe C"),
        ("Karim Zidane", "karim", "kar123", "Université d'Alger", "2e année médecine", "Groupe B"),
    ]

    user_ids = []
    for nom, username, pwd, univ, annee, groupe in demo_users:
        c.execute(
            """INSERT INTO users
            (nom_complet, username, password_hash, universite, annee_etude, groupe, xp, serie_actuelle,
             derniere_activite, date_creation)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (nom, username, hash_password(pwd), univ, annee, groupe, 0, 0,
             (now - timedelta(days=1)).strftime("%Y-%m-%d"), now.strftime("%Y-%m-%d %H:%M:%S")),
        )
        user_ids.append(c.lastrowid)
    conn.commit()

    demo_learnings = [
        (0, "Cardiologie", "Cas clinique", "Approche clinique d'une douleur thoracique",
         "Aujourd'hui j'ai appris à distinguer une douleur thoracique d'origine coronarienne d'une origine pariétale grâce à l'anamnèse et l'ECG.",
         "Je n'ai pas encore bien compris l'interprétation fine du segment ST dans les dérivations postérieures.",
         "Résident", "Moyenne", "Cardiologie, ECG, douleur thoracique"),
        (0, "Urgences", "Compétence clinique", "Prise en charge initiale d'un patient polytraumatisé",
         "J'ai observé la démarche ABCDE pour l'évaluation initiale d'un patient polytraumatisé aux urgences.",
         "La priorisation en cas de plusieurs lésions simultanées reste floue pour moi.",
         "Médecin", "Difficile", "Urgences, traumatologie, ABCDE"),
        (1, "Cardiologie", "Cas clinique", "Interprétation de l'ECG dans la fibrillation auriculaire",
         "Aujourd'hui, j'ai appris à reconnaître une fibrillation auriculaire sur l'ECG : absence d'onde P, rythme irrégulièrement irrégulier.",
         "Je dois encore approfondir le calcul du score CHA2DS2-VASc.",
         "Enseignant", "Moyenne", "Cardiologie, ECG, FA"),
        (1, "Pédiatrie", "Examen clinique", "Examen clinique du nourrisson fébrile",
         "J'ai appris les étapes clés de l'examen d'un nourrisson fébrile et les signes de gravité à rechercher.",
         "La distinction entre fièvre virale bénigne et sepsis débutant reste difficile.",
         "Résident", "Difficile", "Pédiatrie, fièvre, nourrisson"),
        (2, "Chirurgie", "Cas clinique", "Diagnostic différentiel d'une douleur abdominale aiguë",
         "J'ai appris à construire un diagnostic différentiel structuré devant une douleur de la fosse iliaque droite.",
         "L'interprétation des examens complémentaires en cas de doute diagnostique.",
         "Médecin", "Moyenne", "Chirurgie, abdomen, urgence"),
        (2, "Neurologie", "Examen clinique", "Examen neurologique de base",
         "J'ai pratiqué l'examen des paires crâniennes et de la force musculaire segmentaire.",
         "La cotation précise de la force musculaire (échelle MRC).",
         "Enseignant", "Facile", "Neurologie, examen clinique"),
        (3, "Gynécologie", "Cas clinique", "Suivi d'une grossesse à terme",
         "J'ai appris les éléments de surveillance clinique d'une grossesse à terme en consultation.",
         "L'interprétation du monitoring fœtal reste à approfondir.",
         "Médecin", "Moyenne", "Gynécologie, grossesse, suivi"),
        (3, "Psychiatrie", "Compétence clinique", "Entretien avec un patient anxieux",
         "J'ai observé la conduite d'un entretien structuré avec un patient présentant un trouble anxieux généralisé.",
         "Les techniques de reformulation empathique restent à travailler.",
         "Résident", "Moyenne", "Psychiatrie, entretien, anxiété"),
        (4, "Dermatologie", "Cas clinique", "Reconnaissance des lésions cutanées primaires",
         "J'ai appris à différencier macules, papules et vésicules lors d'un examen dermatologique.",
         "La description sémiologique précise reste parfois imprécise pour moi.",
         "Enseignant", "Facile", "Dermatologie, sémiologie"),
        (4, "Radiologie", "Examen clinique", "Lecture de base d'une radiographie thoracique",
         "J'ai appris la méthode ABCDE de lecture systématique d'une radiographie du thorax.",
         "La détection de petits épanchements pleuraux reste difficile.",
         "Médecin", "Moyenne", "Radiologie, thorax"),
        (0, "Orthopédie", "Cas clinique", "Prise en charge d'une entorse de cheville",
         "J'ai appris les critères d'Ottawa pour décider de la nécessité d'une radiographie après entorse.",
         "La classification de gravité des entorses ligamentaires.",
         "Résident", "Facile", "Orthopédie, entorse, urgences"),
        (1, "Médecine interne", "Cas clinique", "Bilan d'une anémie microcytaire",
         "J'ai appris la démarche diagnostique devant une anémie microcytaire, en commençant par le bilan martial.",
         "L'interprétation du bilan en cas de carence martiale associée à une inflammation.",
         "Médecin", "Moyenne", "Médecine interne, anémie, hématologie"),
        (2, "Cardiologie", "Médicament", "Les anticoagulants oraux directs (AOD)",
         "J'ai appris les indications et contre-indications principales des AOD par rapport aux AVK.",
         "L'ajustement posologique en cas d'insuffisance rénale.",
         "Cours", "Moyenne", "Cardiologie, pharmacologie, AOD"),
        (3, "Urgences", "Compétence clinique", "Pose d'une voie veineuse périphérique",
         "J'ai observé puis réalisé la pose d'une voie veineuse périphérique sous supervision.",
         "La gestion des difficultés d'abord veineux chez les patients déshydratés.",
         "Observation personnelle", "Facile", "Urgences, gestes techniques"),
        (4, "Neurologie", "Cas clinique", "Reconnaissance clinique d'un AVC ischémique",
         "J'ai appris à utiliser l'échelle FAST pour la reconnaissance rapide d'un AVC ischémique.",
         "Les critères précis d'éligibilité à la thrombolyse restent à revoir.",
         "Médecin", "Difficile", "Neurologie, AVC, urgence"),
    ]

    learning_ids = []
    for i, (uidx, service, type_app, titre, contenu, non_compris, source, diff, tags) in enumerate(demo_learnings):
        date_creation = (now - timedelta(days=len(demo_learnings) - i)).strftime("%Y-%m-%d %H:%M:%S")
        c.execute(
            """INSERT INTO learnings
            (user_id, service, type_apprentissage, titre, contenu, non_compris, source, difficulte, tags,
             date_creation, confidentialite_confirmee)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)""",
            (user_ids[uidx], service, type_app, titre, contenu, non_compris, source, diff, tags, date_creation),
        )
        learning_ids.append(c.lastrowid)
    conn.commit()

    # Likes de démonstration
    import random
    random.seed(42)
    for lid in learning_ids:
        n_likes = random.randint(0, 4)
        likers = random.sample(user_ids, min(n_likes, len(user_ids)))
        for uid in likers:
            try:
                c.execute(
                    "INSERT INTO likes (learning_id, user_id, date_creation) VALUES (?, ?, ?)",
                    (lid, uid, now.strftime("%Y-%m-%d %H:%M:%S")),
                )
            except sqlite3.IntegrityError:
                pass

    # Commentaires de démonstration
    demo_comments = [
        "Merci pour ce partage, très utile !",
        "Je confirme, j'ai vu un cas similaire cette semaine.",
        "Bonne synthèse, ça m'aide pour ma garde de demain.",
        "As-tu une référence bibliographique sur ce sujet ?",
        "Super résumé, continue comme ça !",
    ]
    for lid in learning_ids[:8]:
        uid = random.choice(user_ids)
        c.execute(
            "INSERT INTO comments (learning_id, user_id, contenu, date_creation) VALUES (?, ?, ?, ?)",
            (lid, uid, random.choice(demo_comments), now.strftime("%Y-%m-%d %H:%M:%S")),
        )
    conn.commit()

    # XP et compteurs pour les utilisateurs de démo (valeurs cohérentes avec l'exemple du cahier des charges)
    xp_values = {user_ids[0]: 1240, user_ids[1]: 1540, user_ids[2]: 1180, user_ids[3]: 950, user_ids[4]: 620}
    series = {user_ids[0]: 12, user_ids[1]: 9, user_ids[2]: 5, user_ids[3]: 3, user_ids[4]: 1}
    for uid, xp in xp_values.items():
        c.execute("UPDATE users SET xp = ?, serie_actuelle = ? WHERE id = ?", (xp, series[uid], uid))
        c.execute(
            "INSERT INTO xp_transactions (user_id, montant, raison, date_creation) VALUES (?, ?, ?, ?)",
            (uid, xp, "Initialisation des données de démonstration", now.strftime("%Y-%m-%d %H:%M:%S")),
        )
    conn.commit()

    # Badge "Premier apprentissage" pour tous les utilisateurs de démo
    badge_row = c.execute("SELECT id FROM badges WHERE code = 'premier_apprentissage'").fetchone()
    if badge_row:
        for uid in user_ids:
            try:
                c.execute(
                    "INSERT INTO user_badges (user_id, badge_id, date_obtention) VALUES (?, ?, ?)",
                    (uid, badge_row["id"], now.strftime("%Y-%m-%d %H:%M:%S")),
                )
            except sqlite3.IntegrityError:
                pass
    conn.commit()
    conn.close()
