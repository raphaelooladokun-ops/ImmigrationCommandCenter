import streamlit as st

from lib import nav
from lib.auth import current_user, logout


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
        if st.button("Log out", use_container_width=True):
            logout()
            nav.go("login")
