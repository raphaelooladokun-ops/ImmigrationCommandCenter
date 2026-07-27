import bcrypt
import streamlit as st

from lib import nav
from lib.db import session_scope
from lib.models import User


def verify_login(email: str, password: str) -> dict | None:
    with session_scope() as session:
        user = session.query(User).filter(User.email == email.lower().strip()).first()
        if not user:
            return None
        if not bcrypt.checkpw(password.encode(), user.password_hash.encode()):
            return None
        return {
            "id": user.id,
            "email": user.email,
            "role": user.role,
            "company_id": user.company_id,
            "full_name": user.full_name,
        }


def current_user() -> dict | None:
    return st.session_state.get("user")


def require_login():
    if not current_user():
        nav.go("login")
        st.stop()


def logout():
    st.session_state.pop("user", None)


def get_secret(name: str) -> str | None:
    """Safe st.secrets lookup — returns None instead of raising when no
    secrets.toml exists at all (e.g. first local run before it's created)."""
    try:
        return st.secrets.get(name)
    except Exception:
        return None
