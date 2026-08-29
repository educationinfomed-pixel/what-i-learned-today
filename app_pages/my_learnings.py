"""Page « Mes apprentissages »."""

import streamlit as st

import models
from utils import format_date_fr
from database import SERVICES, TYPES_APPRENTISSAGE, SOURCES, DIFFICULTES


def render(user):
    st.title("📚 Mes apprentissages")

    col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
    with col1:
        recherche = st.text_input("🔍 Rechercher", placeholder="Titre, contenu ou tag...")
    with col2:
        service = st.selectbox("🏥 Service", ["Tous"] + SERVICES)
    with col3:
        type_apprentissage = st.selectbox("🧠 Type", ["Tous"] + TYPES_APPRENTISSAGE)
    with col4:
        tri = st.selectbox("Tri", ["Plus récent", "Plus ancien"])

    tri_val = "ancien" if tri == "Plus ancien" else "recent"
    apprentissages = models.get_user_learnings(
        user["id"], service=service, type_apprentissage=type_apprentissage,
        recherche=recherche, tri=tri_val,
    )

    st.caption(f"{len(apprentissages)} apprentissage(s) trouvé(s)")

    if not apprentissages:
        st.info("Aucun apprentissage trouvé. Ajoutez votre premier apprentissage depuis le menu !")
        return

    for app in apprentissages:
        with st.container(border=True):
            st.markdown(f"### 🩺 {app['titre']}")
            st.markdown(f"🏥 {app['service']} &nbsp;&nbsp; 🧠 {app['type_apprentissage']} "
                        f"&nbsp;&nbsp; 📅 {format_date_fr(app['date_creation'])}")

            st.markdown("**📝 Ce que j'ai appris :**")
            st.write(app["contenu"])

            if app.get("non_compris"):
                st.markdown("**❓ Ce que je n'ai pas compris :**")
                st.write(app["non_compris"])

            c1, c2 = st.columns(2)
            c1.caption(f"📚 Source : {app.get('source') or '—'}")
            c2.caption(f"⭐ Difficulté : {app.get('difficulte') or '—'}")

            if app.get("tags"):
                tags_html = " ".join(
                    f'<span class="tag-pill">{t.strip()}</span>' for t in app["tags"].split(",") if t.strip()
                )
                st.markdown(tags_html, unsafe_allow_html=True)

            if app["type_apprentissage"] == "Cas clinique" and app.get("motif_consultation"):
                with st.expander("🩺 Détails du cas clinique"):
                    st.write(f"**Tranche d'âge :** {app.get('tranche_age') or '—'}")
                    st.write(f"**Sexe :** {app.get('sexe') or '—'}")
                    st.write(f"**Motif de consultation :** {app.get('motif_consultation') or '—'}")
                    st.write(f"**Histoire clinique :** {app.get('histoire_clinique') or '—'}")
                    st.write(f"**Signes cliniques :** {app.get('signes_cliniques') or '—'}")
                    st.write(f"**Examens complémentaires :** {app.get('examens_complementaires') or '—'}")
                    st.write(f"**Diagnostic éventuel :** {app.get('diagnostic') or '—'}")

            bcol1, bcol2, bcol3 = st.columns([1, 1, 4])
            with bcol1:
                if st.button("✏️ Modifier", key=f"edit_{app['id']}"):
                    st.session_state[f"editing_{app['id']}"] = True
            with bcol2:
                if st.button("🗑️ Supprimer", key=f"del_{app['id']}"):
                    models.delete_learning(app["id"], user["id"])
                    st.success("Apprentissage supprimé.")
                    st.rerun()

            if st.session_state.get(f"editing_{app['id']}"):
                with st.form(f"form_edit_{app['id']}"):
                    st.subheader("✏️ Modifier l'apprentissage")
                    nouveau_titre = st.text_input("Titre", value=app["titre"])
                    nouveau_contenu = st.text_area("Ce que j'ai appris", value=app["contenu"], height=120)
                    nouveau_non_compris = st.text_area(
                        "Ce que je n'ai pas compris", value=app.get("non_compris") or "", height=80
                    )
                    nouveaux_tags = st.text_input("Tags", value=app.get("tags") or "")
                    col_a, col_b = st.columns(2)
                    with col_a:
                        enregistrer = st.form_submit_button("💾 Enregistrer les modifications")
                    with col_b:
                        annuler = st.form_submit_button("Annuler")
                    if enregistrer:
                        models.update_learning(
                            app["id"], titre=nouveau_titre.strip(), contenu=nouveau_contenu.strip(),
                            non_compris=nouveau_non_compris.strip(), tags=nouveaux_tags.strip(),
                        )
                        st.session_state[f"editing_{app['id']}"] = False
                        st.success("Modifications enregistrées.")
                        st.rerun()
                    if annuler:
                        st.session_state[f"editing_{app['id']}"] = False
                        st.rerun()
