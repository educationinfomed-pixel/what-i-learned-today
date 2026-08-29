"""Page « Base de connaissances »."""

import streamlit as st

import models
from utils import format_date_fr

SPECIALITES = [
    "Toutes", "Cardiologie", "Pneumologie", "Neurologie", "Gastro-entérologie",
    "Néphrologie", "Pédiatrie", "Chirurgie", "Urgences", "Gynécologie",
    "Orthopédie", "Dermatologie", "Psychiatrie", "Radiologie",
]


def render(user):
    st.title("📖 Base de connaissances")
    st.warning("⚠️ Contenu à but pédagogique uniquement. Les décisions cliniques doivent toujours "
               "être prises sous supervision médicale appropriée.")

    col1, col2 = st.columns([2, 1])
    with col1:
        recherche = st.text_input("🔍 Rechercher dans les connaissances partagées",
                                   placeholder="Mot-clé, pathologie, symptôme...")
    with col2:
        specialite = st.selectbox("Spécialité", SPECIALITES)

    resultats = models.search_knowledge_base(recherche=recherche, service=specialite)
    st.caption(f"{len(resultats)} résultat(s) trouvé(s)")

    for r in resultats:
        with st.container(border=True):
            st.markdown(f"**🩺 {r['titre']}**")
            st.markdown(f"👤 {r['nom_complet']} ({r['annee_etude']}) · 🏥 {r['service']} "
                        f"· 📅 {format_date_fr(r['date_creation'])}")
            st.write(r["contenu"][:300] + ("..." if len(r["contenu"]) > 300 else ""))
            if r.get("tags"):
                tags_html = " ".join(
                    f'<span class="tag-pill">{t.strip()}</span>' for t in r["tags"].split(",") if t.strip()
                )
                st.markdown(tags_html, unsafe_allow_html=True)
