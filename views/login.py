import streamlit as st

from lib.auth import verify_login, get_secret
from lib.theme import inject_css


def render():
    inject_css()
    st.markdown(
        """
        <div style="max-width:420px;margin:4rem auto 0;">
        <div style="display:flex;align-items:center;gap:0.6rem;margin-bottom:1.5rem;">
          <div style="width:36px;height:36px;border-radius:9px;background:linear-gradient(135deg,#1ABC9C,#0A2540);"></div>
          <div>
            <div class="icc-title" style="font-size:1.2rem;font-weight:800;">Rabbi Consult</div>
            <div style="font-size:0.8rem;color:#5b6b7e;font-weight:700;">Immigration Compliance Command Center</div>
          </div>
        </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, col, _ = st.columns([1, 2, 1])
    with col:
        with st.form("login_form"):
            email = st.text_input("Email", placeholder="officer@rabbiconsult.com")
            password = st.text_input("Password", type="password", placeholder="password123")
            submitted = st.form_submit_button("Sign in", use_container_width=True, type="primary")

        if submitted:
            user = verify_login(email, password)
            if not user:
                st.error("Invalid credentials")
            else:
                st.session_state["user"] = user
                st.rerun()

        st.caption(
            "Demo logins (password: `password123`):\n\n"
            "officer@rabbiconsult.com · principal@rabbiconsult.com · client@geetaplastic.com"
        )

        with st.expander("⚙️ First-time setup"):
            st.caption(
                "Creates the database tables (if they don't exist yet) and makes sure "
                "the Sample company set (Geeta Plastic Products + Altius Manufacturing, "
                "for sales demos) and the demo login accounts above are present. "
                "**Safe to run any time** — it never deletes or overwrites real data; "
                "it only adds what's missing."
            )
            expected = get_secret("SETUP_PASSWORD")
            if not expected:
                st.warning(
                    "No `SETUP_PASSWORD` is configured in this app's Secrets, so this "
                    "panel is disabled. Add one (Settings → Secrets) to enable it."
                )
            else:
                setup_pw = st.text_input("Setup password", type="password", key="setup_pw")
                if st.button("Run setup"):
                    if setup_pw != expected:
                        st.error("Incorrect setup password.")
                    else:
                        with st.spinner("Setting up the database — this takes a few seconds…"):
                            from seed import seed as ensure_sample_data

                            ensure_sample_data()
                        st.success("Done. Log in above with the demo accounts.")
