"""Page « Mes badges »."""

import streamlit as st

import models
from utils import format_date_fr


def render(user):
    st.title("🏅 Mes badges")

    tous_badges = models.get_all_badges_with_status(user["id"])
    obtenus = [b for b in tous_badges if b["date_obtention"]]
    non_obtenus = [b for b in tous_badges if not b["date_obtention"]]

    st.caption(f"{len(obtenus)} badge(s) obtenu(s) sur {len(tous_badges)}")

    if obtenus:
        st.subheader("✅ Badges obtenus")
        cols = st.columns(3)
        for i, b in enumerate(obtenus):
            with cols[i % 3]:
                with st.container(border=True):
                    st.markdown(f"## {b['icone']}")
                    st.markdown(f"**{b['nom']}**")
                    st.caption(b["description"])
                    st.caption(f"Obtenu le {format_date_fr(b['date_obtention'])}")

    if non_obtenus:
        st.subheader("🔒 Badges à débloquer")
        cols = st.columns(3)
        for i, b in enumerate(non_obtenus):
            with cols[i % 3]:
                with st.container(border=True):
                    st.markdown(f"## {b['icone']}")
                    st.markdown(f"**{b['nom']}**")
                    st.caption(b["description"])
                    st.caption("Non obtenu")
