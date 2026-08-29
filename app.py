"""
app.py
Point d'entrée principal de l'application "What I Learned Today – Medical Students".
"""

import streamlit as st

from database import init_db, seed_demo_data, ANNEES_ETUDE
import auth

from app_pages import (
    home, add_learning, my_learnings, community, clinical_skills,
    daily_challenge, leaderboard, badges, profile, knowledge_base, settings,
)

st.set_page_config(
    page_title="What I Learned Today – Medical Students",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Initialisation de la base de données -----------------------------------
init_db()
seed_demo_data()

# --- Styles CSS personnalisés -------------------------------------------------
st.markdown("""
<style>
    .main .block-container {padding-top: 2rem;}
    .stat-card {
        background: linear-gradient(135deg, #0e7c86 0%, #0a5c66 100%);
        color: white; border-radius: 12px; padding: 18px; text-align: center;
    }
    .stat-card h2 {margin: 0; font-size: 1.8rem;}
    .stat-card p {margin: 0; opacity: 0.9; font-size: 0.85rem;}
    .learning-card {
        border: 1px solid #e0e0e0; border-radius: 12px; padding: 18px;
        margin-bottom: 14px; background-color: #ffffff;
    }
    .badge-pill {
        display: inline-block; background-color: #eef6f6; color: #0e7c86;
        border-radius: 20px; padding: 4px 12px; margin: 2px; font-size: 0.8rem;
    }
    .tag-pill {
        display: inline-block; background-color: #f0f2f6; color: #333;
        border-radius: 14px; padding: 2px 10px; margin: 2px; font-size: 0.75rem;
    }
</style>
""", unsafe_allow_html=True)

# --- Gestion de la session ----------------------------------------------------
if "user" not in st.session_state:
    st.session_state.user = None
if "page" not in st.session_state:
    st.session_state.page = "🏠 Accueil"


def refresh_user():
    """Recharge les données de l'utilisateur connecté depuis la base."""
    if st.session_state.user:
        st.session_state.user = auth.get_user_by_id(st.session_state.user["id"])


def show_login_register():
    st.markdown("## 🩺 What I Learned Today")
    st.caption("Chaque jour de stage devient une opportunité d'apprentissage collectif.")

    onglet_connexion, onglet_inscription = st.tabs(["🔐 Connexion", "📝 Inscription"])

    with onglet_connexion:
        st.info("💡 Compte de démonstration : identifiant **demo**, mot de passe **demo123**")
        with st.form("form_connexion"):
            username = st.text_input("Nom d'utilisateur")
            password = st.text_input("Mot de passe", type="password")
            submit = st.form_submit_button("Se connecter", use_container_width=True)
            if submit:
                user = auth.login_user(username, password)
                if user:
                    st.session_state.user = user
                    st.session_state.page = "🏠 Accueil"
                    st.success("Connexion réussie !")
                    st.rerun()
                else:
                    st.error("Nom d'utilisateur ou mot de passe incorrect.")

    with onglet_inscription:
        with st.form("form_inscription"):
            nom_complet = st.text_input("Nom complet *")
            username = st.text_input("Nom d'utilisateur *")
            password = st.text_input("Mot de passe *", type="password")
            universite = st.text_input("Université")
            annee_etude = st.selectbox("Année d'étude *", ANNEES_ETUDE)
            groupe = st.text_input("Groupe")
            submit = st.form_submit_button("Créer mon compte", use_container_width=True)
            if submit:
                succes, message = auth.register_user(
                    nom_complet, username, password, universite, annee_etude, groupe
                )
                if succes:
                    st.success(message)
                else:
                    st.error(message)


def show_sidebar():
    with st.sidebar:
        st.markdown("### 🩺 What I Learned Today")
        user = st.session_state.user
        st.markdown(f"**{user['nom_complet']}**")
        st.caption(f"{user['annee_etude']} • {user.get('universite') or ''}")
        st.markdown(f"⭐ **{user['xp']}** XP &nbsp;&nbsp; 🔥 **{user['serie_actuelle']}** jours")
        st.divider()

        menu = [
            "🏠 Accueil",
            "📝 Ajouter un apprentissage",
            "📚 Mes apprentissages",
            "👥 Communauté",
            "🩺 Compétences cliniques",
            "🧠 Défi du jour",
            "📖 Base de connaissances",
            "🏆 Classement",
            "🏅 Mes badges",
            "👤 Mon profil",
            "⚙️ Paramètres",
        ]
        choix = st.radio("Navigation", menu, index=menu.index(st.session_state.page)
                          if st.session_state.page in menu else 0, label_visibility="collapsed")
        st.session_state.page = choix

        st.divider()
        if st.button("🚪 Déconnexion", use_container_width=True):
            st.session_state.user = None
            st.session_state.page = "🏠 Accueil"
            st.rerun()


def route_page():
    refresh_user()
    user = st.session_state.user
    page = st.session_state.page

    if page == "🏠 Accueil":
        home.render(user)
    elif page == "📝 Ajouter un apprentissage":
        add_learning.render(user)
    elif page == "📚 Mes apprentissages":
        my_learnings.render(user)
    elif page == "👥 Communauté":
        community.render(user)
    elif page == "🩺 Compétences cliniques":
        clinical_skills.render(user)
    elif page == "🧠 Défi du jour":
        daily_challenge.render(user)
    elif page == "📖 Base de connaissances":
        knowledge_base.render(user)
    elif page == "🏆 Classement":
        leaderboard.render(user)
    elif page == "🏅 Mes badges":
        badges.render(user)
    elif page == "👤 Mon profil":
        profile.render(user)
    elif page == "⚙️ Paramètres":
        settings.render(user)


# --- Point d'entrée ------------------------------------------------------------
if st.session_state.user is None:
    show_login_register()
else:
    show_sidebar()
    route_page()
