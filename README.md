# 🩺 What I Learned Today – Medical Students

Application de suivi et de partage d'apprentissages cliniques pour les étudiants en médecine en stage hospitalier.

> **« Chaque jour de stage devient une opportunité d'apprentissage collectif. »**

---

## 1. Présentation

**What I Learned Today** permet à chaque étudiant en médecine (de la 1ʳᵉ à la 6ᵉ année) de :

- noter ce qu'il apprend pendant son stage ;
- conserver son expérience clinique ;
- partager ses connaissances avec ses collègues ;
- découvrir ce que les autres étudiants ont appris ;
- développer progressivement ses compétences cliniques ;
- participer à des défis médicaux quotidiens ;
- gagner des points XP, maintenir une série de jours d'apprentissage et obtenir des badges ;
- se comparer aux autres via un classement général ou par année d'étude.

L'intégralité de l'interface utilisateur est en **français**.

---

## 2. Fonctionnalités

- 👤 Inscription / connexion sécurisée (mots de passe hachés avec sel, PBKDF2-HMAC-SHA256)
- 🏠 Tableau de bord personnalisé (XP, série, classement, progression, fil communautaire)
- 📝 Ajout d'apprentissages (cas clinique, compétence, examen, médicament, etc.)
- 🔐 Protections dédiées à la **confidentialité des patients** (avertissement + case de confirmation obligatoire pour tout cas clinique)
- 📚 Gestion de « Mes apprentissages » : recherche, filtres, tri, modification, suppression
- 👥 Communauté : likes, commentaires, signets
- 🩺 Suivi des compétences cliniques (Observée / Réalisée / Maîtrisée) avec barre de progression
- 🧠 Défi médical du jour (5 questions, 20 questions de démonstration incluses, extensible)
- 📖 Base de connaissances consultable par mot-clé et par spécialité
- 🏆 Classement général et classement filtrable par année d'étude (semaine / mois / depuis le début)
- 🏅 Badges attribués automatiquement selon des conditions réelles
- 📊 Statistiques personnelles avec graphiques (Pandas + Streamlit)
- 👤 Profil complet avec toutes les statistiques de l'étudiant
- ⚙️ Paramètres (modification du profil, changement de mot de passe)

---

## 3. Technologies

- **Python 3.10+**
- **Streamlit** (interface)
- **SQLite** (base de données locale, fichier unique)
- **Pandas** (statistiques et graphiques)

Aucune API payante n'est utilisée. L'application fonctionne entièrement en local, y compris sous Windows.

---

## 4. Installation (Windows)

### Prérequis

- Python 3.10 ou supérieur installé et accessible dans le PATH (`python --version`)

### Étapes

```bash
# 1. Se placer dans le dossier du projet
cd what_i_learned_today

# 2. Créer l'environnement virtuel
python -m venv venv

# 3. Activer l'environnement virtuel
venv\Scripts\activate

# 4. Installer les dépendances
pip install -r requirements.txt

# 5. Lancer l'application
streamlit run app.py
```

L'application s'ouvre automatiquement dans votre navigateur à l'adresse `http://localhost:8501`.

Sous macOS / Linux, remplacez l'étape 3 par : `source venv/bin/activate`

---

## 5. Structure du projet

```text
what_i_learned_today/
│
├── app.py              # Point d'entrée : authentification, navigation, routage
├── database.py         # Schéma SQLite, connexion, initialisation, données de démo
├── models.py            # Accès aux données (apprentissages, communauté, classement...)
├── auth.py              # Inscription, connexion, hachage des mots de passe
├── xp.py                # Module indépendant du système de points XP
├── utils.py              # Série quotidienne, attribution des badges, mise en forme
├── requirements.txt
├── README.md
│
├── app_pages/            # Pages de l'application (une par fonctionnalité)
│   ├── home.py
│   ├── add_learning.py
│   ├── my_learnings.py
│   ├── community.py
│   ├── clinical_skills.py
│   ├── daily_challenge.py
│   ├── knowledge_base.py
│   ├── leaderboard.py
│   ├── badges.py
│   ├── profile.py
│   └── settings.py
│
├── database/
│   └── learning.db      # Base SQLite (créée et pré-remplie automatiquement)
│
└── assets/
```

> ℹ️ **Remarque sur la structure** : le dossier des pages a été nommé `app_pages/` plutôt que `pages/`.
> En effet, Streamlit détecte automatiquement tout dossier nommé `pages/` et génère sa **propre**
> barre de navigation multipage, ce qui entrerait en conflit avec le menu latéral personnalisé en
> français demandé dans le cahier des charges (et empêcherait de bloquer l'accès tant que
> l'utilisateur n'est pas connecté). Le reste de la structure suit fidèlement celle demandée.

---

## 6. Base de données

La base SQLite (`database/learning.db`) est créée et initialisée automatiquement au premier
lancement (tables, index, compétences, badges, banque de questions). Tables principales :

`users`, `learnings`, `likes`, `comments`, `bookmarks`, `skills`, `user_skills`,
`questions`, `answers`, `badges`, `user_badges`, `xp_transactions`.

Toutes les requêtes utilisent du SQL paramétré (protection contre les injections SQL).

---

## 7. Compte de démonstration

Au premier lancement, 5 étudiants fictifs, 15 apprentissages, 20 questions, des commentaires,
des likes et des badges sont créés automatiquement.

| Identifiant | Mot de passe | Profil |
|---|---|---|
| `demo` | `demo123` | Ahmed Benali — 3e année médecine |
| `sara` | `sara123` | Sara Amrani — 4e année médecine |
| `mohamed` | `moh123` | Mohamed Cherif — 3e année médecine |
| `yasmine` | `yas123` | Yasmine Belkacem — 5e année médecine |
| `karim` | `kar123` | Karim Zidane — 2e année médecine |

Toutes les données de démonstration sont fictives.

---

## 8. Tester les fonctionnalités

1. **Connexion** : utilisez le compte `demo` / `demo123`, ou créez un nouveau compte depuis
   l'onglet « Inscription » (années disponibles : 1ʳᵉ à 6ᵉ année médecine).
2. **Ajouter un apprentissage** : menu « Ajouter un apprentissage » → remplissez le formulaire.
   Choisissez « Cas clinique » pour voir apparaître les champs cliniques et la case de
   confirmation de confidentialité obligatoire.
3. **Mes apprentissages** : recherchez, filtrez par service/type, modifiez ou supprimez une entrée.
4. **Communauté** : likez, commentez et enregistrez les publications d'autres étudiants
   (essayez avec plusieurs comptes de démonstration).
5. **Compétences cliniques** : changez le statut d'une compétence et observez la barre de
   progression se mettre à jour.
6. **Défi du jour** : répondez aux 5 questions et vérifiez le gain de XP et l'explication affichée.
7. **Base de connaissances** : recherchez par mot-clé ou filtrez par spécialité.
8. **Classement** : comparez le classement général et le classement filtré par année d'étude,
   sur la semaine, le mois ou depuis le début.
9. **Mes badges** : ajoutez plusieurs apprentissages pour débloquer progressivement des badges.
10. **Mon profil** : consultez vos statistiques et graphiques de répartition.
11. **Paramètres** : modifiez vos informations ou votre mot de passe.

---

## 9. Améliorations futures recommandées

- Connecter un **Tuteur médical IA** (le projet est structuré pour cela : le point d'ajout
  de cette fonctionnalité serait un nouveau module `ai_tutor.py` interrogé depuis les pages
  `add_learning.py` et `daily_challenge.py`, sans modifier le schéma de données existant).
- Migrer progressivement vers l'architecture cible :
  `Streamlit → FastAPI → PostgreSQL → Application Web / Mobile`.
  La séparation actuelle entre `models.py` (accès aux données) et les pages facilite cette
  migration : il suffira de réimplémenter `models.py`/`database.py` derrière une API FastAPI.
- Ajouter la pagination sur les flux « Communauté » et « Base de connaissances » lorsque le
  volume de données augmentera.
- Ajouter des tests automatisés (pytest) sur les modules `auth.py`, `xp.py` et `utils.py`.
- Ajouter la possibilité, pour un enseignant/encadrant, d'ajouter de nouvelles questions au
  défi du jour directement depuis l'interface.
- Ajouter l'export PDF des statistiques et apprentissages personnels.
