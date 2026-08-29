"""Page « Communauté »."""

import streamlit as st

import models
import xp as xp_module
from utils import format_date_fr, check_and_award_badges


def render(user):
    st.title("👥 Communauté")
    st.caption("Découvrez ce que vos collègues ont appris aujourd'hui.")

    publications = models.get_community_feed(limit=50)

    if not publications:
        st.info("Aucune publication pour le moment.")
        return

    for pub in publications:
        with st.container(border=True):
            st.markdown(f"**👤 {pub['nom_complet']}** · {pub['annee_etude']} · {pub['service']}")
            st.markdown(f"🩺 **{pub['titre']}**")
            st.caption(format_date_fr(pub["date_creation"]))
            st.write(pub["contenu"][:400] + ("..." if len(pub["contenu"]) > 400 else ""))

            if pub.get("tags"):
                tags_html = " ".join(
                    f'<span class="tag-pill">{t.strip()}</span>' for t in pub["tags"].split(",") if t.strip()
                )
                st.markdown(tags_html, unsafe_allow_html=True)

            nb_likes = models.count_likes(pub["id"])
            deja_aime = models.is_liked(pub["id"], user["id"])
            deja_enregistre = models.is_bookmarked(pub["id"], user["id"])
            commentaires = models.get_comments(pub["id"])

            c1, c2, c3, c4 = st.columns([1, 1, 1, 3])
            with c1:
                label_like = f"❤️ {nb_likes}" if not deja_aime else f"💔 {nb_likes}"
                if st.button(label_like, key=f"like_{pub['id']}"):
                    liked, _ = models.toggle_like(pub["id"], user["id"])
                    if liked and pub["user_id"] != user["id"]:
                        xp_module.add_xp(pub["user_id"], xp_module.XP_RECEVOIR_LIKE,
                                          "Like reçu sur une publication")
                    st.rerun()
            with c2:
                st.markdown(f"💬 {len(commentaires)}")
            with c3:
                label_bm = "🔖 Enregistré" if deja_enregistre else "🔖 Enregistrer"
                if st.button(label_bm, key=f"bm_{pub['id']}"):
                    models.toggle_bookmark(pub["id"], user["id"])
                    st.rerun()

            with st.expander(f"💬 Voir les commentaires ({len(commentaires)})"):
                for com in commentaires:
                    cc1, cc2 = st.columns([5, 1])
                    with cc1:
                        st.markdown(f"**{com['nom_complet']}** · {format_date_fr(com['date_creation'])}")
                        st.write(com["contenu"])
                    with cc2:
                        if com["user_id"] == user["id"]:
                            if st.button("🗑️", key=f"delcom_{com['id']}"):
                                models.delete_comment(com["id"], user["id"])
                                st.rerun()
                    st.divider()

                nouveau_commentaire = st.text_input(
                    "Ajouter un commentaire", key=f"comment_input_{pub['id']}",
                    placeholder="Écrivez votre commentaire...",
                )
                if st.button("Publier le commentaire", key=f"submit_comment_{pub['id']}"):
                    if nouveau_commentaire.strip():
                        models.add_comment(pub["id"], user["id"], nouveau_commentaire.strip())
                        xp_module.add_xp(user["id"], xp_module.XP_COMMENTAIRE, "Commentaire ajouté")
                        check_and_award_badges(user["id"])
                        st.success("Commentaire ajouté ! +5 XP")
                        st.rerun()
                    else:
                        st.warning("Le commentaire ne peut pas être vide.")
