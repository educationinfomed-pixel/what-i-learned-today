"""Page d'ajout d'un apprentissage."""

import streamlit as st
from datetime import datetime

import models
import xp as xp_module
from utils import update_streak, check_and_award_badges
from database import SERVICES, TYPES_APPRENTISSAGE, SOURCES, DIFFICULTES


def render(user):
    st.title("📝 Ajouter un apprentissage")
    st.caption(f"📅 Date : {datetime.now().strftime('%d/%m/%Y')}")

    service = st.selectbox("🏥 Service", SERVICES)
    type_apprentissage = st.selectbox("🧠 Type d'apprentissage", TYPES_APPRENTISSAGE)
    titre = st.text_input("📌 Titre", placeholder="Ex : Approche clinique d'une douleur thoracique")
    contenu = st.text_area("📝 Qu'avez-vous appris aujourd'hui ?", height=150,
                            placeholder="Décrivez ce que vous avez appris...")
    non_compris = st.text_area("❓ Qu'est-ce que vous n'avez pas encore compris ?", height=100,
                                placeholder="Décrivez vos doutes ou questions restantes...")

    col1, col2 = st.columns(2)
    with col1:
        source = st.selectbox("📚 Source", SOURCES)
    with col2:
        difficulte = st.selectbox("⭐ Difficulté", DIFFICULTES)

    tags = st.text_input("🏷️ Tags", placeholder="Ex : Cardiologie, ECG, douleur thoracique")

    cas_clinique_data = {}
    if type_apprentissage == "Cas clinique":
        st.markdown("---")
        st.warning("⚠️ Ne saisissez jamais d'informations permettant d'identifier un patient "
                    "(nom, prénom, numéro de dossier, téléphone, adresse, photo, etc.).")
        st.subheader("🩺 Détails du cas clinique")

        c1, c2 = st.columns(2)
        with c1:
            cas_clinique_data["tranche_age"] = st.selectbox(
                "Tranche d'âge",
                ["0-1 an", "1-5 ans", "6-12 ans", "13-18 ans", "19-40 ans", "41-65 ans", "65 ans et plus"],
            )
        with c2:
            cas_clinique_data["sexe"] = st.selectbox("Sexe", ["Masculin", "Féminin"])

        cas_clinique_data["motif_consultation"] = st.text_area("Motif de consultation", height=80)
        cas_clinique_data["histoire_clinique"] = st.text_area("Histoire clinique", height=100)
        cas_clinique_data["signes_cliniques"] = st.text_area("Signes cliniques", height=100)
        cas_clinique_data["examens_complementaires"] = st.text_area("Examens complémentaires", height=80)
        cas_clinique_data["diagnostic"] = st.text_input("Diagnostic éventuel")

        confirmation = st.checkbox(
            "☑️ Je confirme que ce cas ne contient aucune information permettant d'identifier le patient."
        )
        cas_clinique_data["confidentialite_confirmee"] = confirmation
    else:
        confirmation = True  # non requis pour les autres types

    st.markdown("---")
    if st.button("💾 Enregistrer l'apprentissage", type="primary", use_container_width=True):
        erreurs = []
        if not titre.strip():
            erreurs.append("Le titre est obligatoire.")
        if not contenu.strip():
            erreurs.append("Veuillez décrire ce que vous avez appris.")
        if type_apprentissage == "Cas clinique" and not confirmation:
            erreurs.append("Vous devez confirmer l'absence d'informations identifiantes pour enregistrer un cas clinique.")

        if erreurs:
            for e in erreurs:
                st.error(e)
        else:
            learning_id = models.create_learning(
                user_id=user["id"], service=service, type_apprentissage=type_apprentissage,
                titre=titre.strip(), contenu=contenu.strip(), non_compris=non_compris.strip(),
                source=source, difficulte=difficulte, tags=tags.strip(),
                cas_clinique_data=cas_clinique_data if type_apprentissage == "Cas clinique" else None,
            )
            xp_gagne = xp_module.xp_for_learning(type_apprentissage)
            xp_module.add_xp(user["id"], xp_gagne, f"Ajout d'un apprentissage : {titre.strip()}")
            nouvelle_serie = update_streak(user["id"])
            check_and_award_badges(user["id"])

            st.success(f"✅ Apprentissage enregistré avec succès ! +{xp_gagne} XP · 🔥 Série : {nouvelle_serie} jours")
            st.balloons()
