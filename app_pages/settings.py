"""Page « Paramètres »."""

import streamlit as st

from database import get_connection, ANNEES_ETUDE
from auth import verify_password, hash_password


def render(user):
    st.title("⚙️ Paramètres")

    st.subheader("👤 Informations du compte")
    with st.form("form_infos"):
        universite = st.text_input("Université", value=user.get("universite") or "")
        annee_etude = st.selectbox(
            "Année d'étude", ANNEES_ETUDE,
            index=ANNEES_ETUDE.index(user["annee_etude"]) if user["annee_etude"] in ANNEES_ETUDE else 0,
        )
        groupe = st.text_input("Groupe", value=user.get("groupe") or "")
        if st.form_submit_button("💾 Enregistrer les modifications"):
            conn = get_connection()
            conn.execute(
                "UPDATE users SET universite = ?, annee_etude = ?, groupe = ? WHERE id = ?",
                (universite.strip(), annee_etude, groupe.strip(), user["id"]),
            )
            conn.commit()
            conn.close()
            st.success("Informations mises à jour avec succès.")
            st.rerun()

    st.markdown("---")
    st.subheader("🔒 Changer le mot de passe")
    with st.form("form_mdp"):
        ancien_mdp = st.text_input("Mot de passe actuel", type="password")
        nouveau_mdp = st.text_input("Nouveau mot de passe", type="password")
        confirmation_mdp = st.text_input("Confirmer le nouveau mot de passe", type="password")
        if st.form_submit_button("🔒 Mettre à jour le mot de passe"):
            conn = get_connection()
            row = conn.execute("SELECT password_hash FROM users WHERE id = ?", (user["id"],)).fetchone()
            if not verify_password(ancien_mdp, row["password_hash"]):
                st.error("Le mot de passe actuel est incorrect.")
            elif len(nouveau_mdp) < 4:
                st.error("Le nouveau mot de passe doit contenir au moins 4 caractères.")
            elif nouveau_mdp != confirmation_mdp:
                st.error("Les deux mots de passe ne correspondent pas.")
            else:
                conn.execute(
                    "UPDATE users SET password_hash = ? WHERE id = ?",
                    (hash_password(nouveau_mdp), user["id"]),
                )
                conn.commit()
                st.success("Mot de passe mis à jour avec succès.")
            conn.close()
