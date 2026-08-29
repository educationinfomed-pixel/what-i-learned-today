"""Page « Mon profil »."""

import streamlit as st
import pandas as pd

import models
from utils import clinical_progress_percent


def render(user):
    st.title("👤 Mon profil")

    col1, col2 = st.columns([1, 2])
    with col1:
        st.markdown("## 🧑‍⚕️")
        st.markdown(f"### {user['nom_complet']}")
        st.caption(f"@{user['username']}")

    with col2:
        st.markdown(f"**🎓 Université :** {user.get('universite') or '—'}")
        st.markdown(f"**📚 Année d'étude :** {user['annee_etude']}")
        st.markdown(f"**👥 Groupe :** {user.get('groupe') or '—'}")

    st.markdown("---")

    rang, total = models.get_user_rank(user["id"])
    stats = models.get_user_stats(user["id"])
    progression = clinical_progress_percent(user["id"])
    badges = models.get_all_badges_with_status(user["id"])
    nb_badges = len([b for b in badges if b["date_obtention"]])

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("⭐ XP total", user["xp"])
    c2.metric("🏆 Classement", f"#{rang}" if rang else "—")
    c3.metric("🔥 Série actuelle", f"{user['serie_actuelle']} jours")
    c4.metric("📚 Apprentissages", stats["total"])

    st.markdown("---")
    st.subheader("📊 Statistiques")
    col_a, col_b = st.columns(2)
    with col_a:
        cas_cliniques = next((t["n"] for t in stats["par_type"] if t["type_apprentissage"] == "Cas clinique"), 0)
        st.metric("Cas cliniques", cas_cliniques)
        st.metric("Type d'apprentissage préféré", stats["type_prefere"])
    with col_b:
        st.metric("Service le plus fréquent", stats["service_frequent"])
        st.metric("🏅 Badges obtenus", nb_badges)

    if stats["par_type"]:
        st.markdown("---")
        st.subheader("📈 Répartition par type d'apprentissage")
        df_type = pd.DataFrame(stats["par_type"]).set_index("type_apprentissage")
        st.bar_chart(df_type)

    if stats["par_service"]:
        st.subheader("📈 Répartition par service")
        df_service = pd.DataFrame(stats["par_service"]).set_index("service")
        st.bar_chart(df_service)

    st.markdown("---")
    st.subheader("🩺 Progression clinique")
    st.progress(progression / 100)
    st.caption(f"{progression} % des compétences cliniques acquises")

    if nb_badges:
        st.markdown("---")
        st.subheader("🏅 Mes badges")
        obtenus = [b for b in badges if b["date_obtention"]]
        badges_html = " ".join(f'<span class="badge-pill">{b["icone"]} {b["nom"]}</span>' for b in obtenus)
        st.markdown(badges_html, unsafe_allow_html=True)
