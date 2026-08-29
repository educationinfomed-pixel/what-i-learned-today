"""Page d'accueil / Tableau de bord."""

import streamlit as st
import models
from utils import format_date_fr


def render(user):
    st.title("🩺 What I Learned Today")
    st.markdown(f"### Bonjour {user['nom_complet'].split(' ')[0]} 👋")

    rang, total = models.get_user_rank(user["id"])
    rang_txt = f"#{rang}" if rang else "—"

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""<div class="stat-card"><h2>🔥 {user['serie_actuelle']}</h2>
                     <p>Jours de série</p></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""<div class="stat-card"><h2>⭐ {user['xp']}</h2>
                     <p>XP total</p></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""<div class="stat-card"><h2>🏆 {rang_txt}</h2>
                     <p>Classement général</p></div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("📚 Qu'avez-vous appris aujourd'hui ?")
    if st.button("➕ Ajouter un apprentissage", type="primary"):
        st.session_state.page = "📝 Ajouter un apprentissage"
        st.rerun()

    st.markdown("---")
    st.subheader("📊 Ma progression")
    stats = models.get_user_stats(user["id"])
    cols = st.columns(4)
    labels = ["Cas cliniques", "Compétences cliniques", "Médicaments", "Examens cliniques"]
    types_map = ["Cas clinique", "Compétence clinique", "Médicament", "Examen clinique"]
    counts = {t["type_apprentissage"]: t["n"] for t in stats["par_type"]}
    for col, label, type_key in zip(cols, labels, types_map):
        col.metric(label, counts.get(type_key, 0))

    st.markdown("---")
    st.subheader("👥 Ce que vos collègues ont appris")
    recents = models.get_recent_learnings_excluding(user["id"], limit=5)
    if not recents:
        st.caption("Aucune publication récente pour le moment.")
    for r in recents:
        with st.container(border=True):
            st.markdown(f"**{r['nom_complet']}** · {r['service']} · {format_date_fr(r['date_creation'])}")
            st.markdown(f"🩺 **{r['titre']}**")
            st.caption(r["contenu"][:180] + ("..." if len(r["contenu"]) > 180 else ""))

    st.markdown("---")
    st.subheader("🏆 Classement hebdomadaire")
    classement = models.get_leaderboard(periode="semaine")[:5]
    medailles = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]
    if not classement:
        st.caption("Pas encore de données pour cette semaine.")
    for i, etu in enumerate(classement):
        st.markdown(f"{medailles[i] if i < 5 else f'{i+1}.'} **{etu['nom_complet']}** — {etu['xp']} XP")
