"""Page « Défi du jour »."""

import streamlit as st

import models
import xp as xp_module
from utils import check_and_award_badges


def render(user):
    st.title("🧠 Défi du jour")
    st.caption("Répondez à 5 questions médicales pour gagner des XP et tester vos connaissances.")

    questions = models.get_daily_questions(user["id"], n=5)
    progres = models.get_challenge_progress_today(user["id"])
    ids_repondues_aujourdhui = {p["question_id"] for p in progres}

    if not questions:
        st.info("Aucune question disponible pour le moment.")
        return

    nb_correct_aujourdhui = sum(1 for p in progres if p["correcte"])
    st.markdown(f"**Progression du jour :** {len(progres)} question(s) répondue(s) · "
                f"✅ {nb_correct_aujourdhui} bonne(s) réponse(s)")
    st.markdown("---")

    for i, q in enumerate(questions, start=1):
        st.subheader(f"Question {i} · {q['categorie']}")
        st.markdown(f"**{q['question']}**")

        options = {
            "A": q["option_a"], "B": q["option_b"], "C": q["option_c"], "D": q["option_d"],
        }

        deja_repondu = q["id"] in ids_repondues_aujourdhui
        key_reponse = f"reponse_{q['id']}"

        if deja_repondu:
            reponse_precedente = next(
                (p for p in progres if p["question_id"] == q["id"]), None
            )
            for lettre, texte in options.items():
                if lettre == q["bonne_reponse"]:
                    st.success(f"{lettre}. {texte} ✅ (bonne réponse)")
                elif reponse_precedente and lettre == reponse_precedente["reponse_donnee"]:
                    st.error(f"{lettre}. {texte} ❌ (votre réponse)")
                else:
                    st.write(f"{lettre}. {texte}")
            st.info(f"💡 Explication : {q['explication']}")
        else:
            choix = st.radio(
                "Votre réponse", list(options.keys()),
                format_func=lambda l: f"{l}. {options[l]}",
                key=key_reponse, index=None,
            )
            if st.button("Valider ma réponse", key=f"valider_{q['id']}"):
                if choix is None:
                    st.warning("Veuillez sélectionner une réponse.")
                else:
                    correcte = (choix == q["bonne_reponse"])
                    models.record_answer(user["id"], q["id"], choix, correcte)
                    if correcte:
                        xp_module.add_xp(user["id"], xp_module.XP_DEFI_REUSSI, "Défi du jour réussi")
                        st.success(f"✅ Bonne réponse ! +{xp_module.XP_DEFI_REUSSI} XP")
                    else:
                        st.error(f"❌ Mauvaise réponse. La bonne réponse était : {q['bonne_reponse']}")
                    st.info(f"💡 Explication : {q['explication']}")
                    check_and_award_badges(user["id"])
                    st.rerun()

        st.markdown("---")
