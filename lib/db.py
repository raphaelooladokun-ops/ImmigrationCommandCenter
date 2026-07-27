import os
import uuid
from contextlib import contextmanager

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session

load_dotenv()


def _resolve_database_url() -> str:
    # On Streamlit Cloud, the connection string lives in Secrets (see
    # .streamlit/secrets.toml locally, or the app's Settings -> Secrets in
    # the cloud dashboard) — st.secrets is the reliable way to read it.
    # Falls back to a plain env var (.env) for non-Streamlit contexts like
    # seed.py, and finally to a local dev default.
    try:
        import streamlit as st

        if "DATABASE_URL" in st.secrets:
            return st.secrets["DATABASE_URL"]
    except Exception:
        pass
    return os.environ.get(
        "DATABASE_URL",
        "postgresql+psycopg2://postgres:postgres@localhost:5432/immigration_command_center",
    )


DATABASE_URL = _resolve_database_url()

engine = create_engine(DATABASE_URL, pool_pre_ping=True, future=True)
SessionLocal = scoped_session(sessionmaker(bind=engine, expire_on_commit=False, future=True))


def new_id() -> str:
    return str(uuid.uuid4())


def get_session():
    return SessionLocal()


@contextmanager
def session_scope():
    """One session per Streamlit rerun — commit on success, rollback on error, always close."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
