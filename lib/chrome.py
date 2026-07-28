import streamlit as st

from lib import nav
from lib.auth import current_user, logout

SHOW_SAMPLE_KEY = "show_sample_data"


def show_sample_data() -> bool:
    """Whether the officer/principal has chosen to see the synthetic Sample
    company set (Geeta/Altius) in lists, triage, and oversight — on by
    default. Clients never see it regardless (they're scoped to their own
    company already)."""
    return st.session_state.get(SHOW_SAMPLE_KEY, True)


def sidebar_chrome():
    user = current_user()
    if not user:
        return
    with st.sidebar:
        st.markdown(
            f"""
            <div style="padding:0.5rem 0 1rem;">
              <div style="font-weight:800;color:#0A2540;">{user['full_name']}</div>
              <div style="font-size:0.78rem;color:#5b6b7e;font-weight:700;">{user['role'].upper()}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if user["role"] in ("officer", "principal"):
            current = st.session_state.get(SHOW_SAMPLE_KEY, True)
            st.session_state[SHOW_SAMPLE_KEY] = st.checkbox("Show Sample data", value=current)
        if st.button("Log out", use_container_width=True):
            logout()
            nav.go("login")
