"""Page « Classement »."""

import streamlit as st

import models
from database import ANNEES_ETUDE

MEDAILLES = ["🥇", "🥈", "🥉"]


def _afficher_classement(board, user_id):
    if not board:
        st.info("Aucune donnée disponible pour cette période.")
        return
    for i, etu in enumerate(board, start=1):
        rang = MEDAILLES[i - 1] if i <= 3 else f"{i}️⃣" if i <= 9 else f"{i}."
        est_utilisateur = etu["id"] == user_id
        ligne = f"{rang} **{etu['nom_complet']}** ({etu['annee_etude']}) — {etu['xp']} XP"
        if est_utilisateur:
            st.success(ligne + " ← Vous")
        else:
            st.markdown(ligne)


def render(user):
    st.title("🏆 Classement")

    onglet_semaine, onglet_mois, onglet_toujours = st.tabs(
        ["Cette semaine", "Ce mois", "Depuis le début"]
    )

    type_classement = st.radio(
        "Type de classement", ["🏆 Classement général", "🎓 Classement par année"], horizontal=True
    )

    annee_filtre = None
    if type_classement == "🎓 Classement par année":
        annee_filtre = st.selectbox("Année", ["Toutes les années"] + ANNEES_ETUDE)

    with onglet_semaine:
        board = models.get_leaderboard(periode="semaine", annee=annee_filtre)
        rang, total = models.get_user_rank(user["id"], periode="semaine", annee=annee_filtre)
        if rang:
            st.caption(f"Votre position cette semaine : #{rang} sur {total}")
        _afficher_classement(board, user["id"])

    with onglet_mois:
        board = models.get_leaderboard(periode="mois", annee=annee_filtre)
        rang, total = models.get_user_rank(user["id"], periode="mois", annee=annee_filtre)
        if rang:
            st.caption(f"Votre position ce mois-ci : #{rang} sur {total}")
        _afficher_classement(board, user["id"])

    with onglet_toujours:
        board = models.get_leaderboard(periode="depuis_toujours", annee=annee_filtre)
        rang, total = models.get_user_rank(user["id"], periode="depuis_toujours", annee=annee_filtre)
        if rang:
            st.caption(f"Votre position depuis le début : #{rang} sur {total}")
        _afficher_classement(board, user["id"])
