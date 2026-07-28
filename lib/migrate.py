"""Idempotent, additive-only schema migrations — safe to run on every app
start. Never drops or truncates anything; only creates what's missing.

Real client data is now entered through this app, so there is deliberately
no destructive path left in the codebase — adding a column here is always
`ADD COLUMN IF NOT EXISTS`, never a drop/recreate.
"""

from sqlalchemy import text

from lib.db import engine
from lib.models import Base

# Append-only. Each statement must be safe to run repeatedly.
_STATEMENTS = [
    "ALTER TABLE companies ADD COLUMN IF NOT EXISTS is_sample BOOLEAN NOT NULL DEFAULT false",
]


_already_run = False


def run_migrations():
    # Idempotent regardless, but this guard avoids re-running the DDL on
    # every Streamlit rerun (once per server process is enough).
    global _already_run
    if _already_run:
        return
    # Creates any wholly-missing tables (safe no-op for tables that already exist).
    Base.metadata.create_all(engine)
    with engine.begin() as conn:
        for stmt in _STATEMENTS:
            conn.execute(text(stmt))
    _already_run = True
