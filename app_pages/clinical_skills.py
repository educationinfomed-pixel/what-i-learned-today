"""Page « Compétences cliniques »."""

import streamlit as st

import models
from utils import clinical_progress_percent

STATUTS = ["Non commencé", "Observée", "Réalisée", "Maîtrisée"]


def render(user):
    st.title("🩺 Compétences cliniques")

    progression = clinical_progress_percent(user["id"])
    st.subheader("Progression clinique")
    st.progress(progression / 100)
    st.caption(f"{progression} % des compétences acquises")

    st.markdown("---")

    skills = models.get_skills_with_status(user["id"])
    categories = {}
    for s in skills:
        categories.setdefault(s["categorie"], []).append(s)

    for categorie, items in categories.items():
        st.subheader(categorie)
        for skill in items:
            col1, col2 = st.columns([3, 2])
            with col1:
                st.markdown(f"**{skill['nom']}**")
            with col2:
                nouveau_statut = st.selectbox(
                    "Statut", STATUTS, index=STATUTS.index(skill["statut"]),
                    key=f"skill_{skill['id']}", label_visibility="collapsed",
                )
                if nouveau_statut != skill["statut"]:
                    models.set_skill_status(user["id"], skill["id"], nouveau_statut)
                    st.rerun()
        st.markdown("---")
