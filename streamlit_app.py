import streamlit as st

from lib import nav
from lib.auth import current_user
from lib.chrome import show_sample_data
from lib.db import session_scope
from lib.migrate import run_migrations
from lib.models import Job, Company
from lib.serialize import serialize_job
from views import login, officer_home, companies, job_detail, returns, client_home, principal_home, import_data

st.set_page_config(page_title="Rabbi Consult — Immigration Compliance Command Center", page_icon="🧭", layout="wide")

run_migrations()

login_page = st.Page(login.render, title="Login", url_path="login")
nav.register("login", login_page)

user = current_user()

if not user:
    pg = st.navigation([login_page], position="hidden")
    pg.run()
    st.stop()


def _red_cell_count(company_scope: str | None) -> int:
    with session_scope() as session:
        q = session.query(Job).join(Company)
        if company_scope:
            q = q.filter(Job.company_id == company_scope)
        if not show_sample_data():
            q = q.filter(Company.is_sample.is_(False))
        jobs = q.all()
        return sum(1 for j in jobs if serialize_job(j)["quadrant"] == "not_ready_expiring")


role = user["role"]
scope = user["company_id"] if role == "client" else None
red_count = _red_cell_count(scope) if role in ("officer", "principal") else 0
badge = f" ({red_count})" if red_count else ""

officer_home_page = st.Page(officer_home.render, title=f"Triage{badge}", icon="🏠", url_path="home")
principal_home_page = st.Page(principal_home.render, title=f"Overview{badge}", icon="🏠", url_path="phome")
client_home_page = st.Page(client_home.render, title="My Company", icon="🏠", url_path="chome")
companies_page = st.Page(companies.render, title="Companies", icon="🏢", url_path="companies")
job_page = st.Page(job_detail.render, title="Job", icon="📋", url_path="job")
returns_page = st.Page(returns.render, title="Monthly Returns", icon="🗓️", url_path="returns")
import_page = st.Page(import_data.render, title="Import Data", icon="📥", url_path="import")

nav.register("officer_home", officer_home_page)
nav.register("principal_home", principal_home_page)
nav.register("client_home", client_home_page)
nav.register("companies", companies_page)
nav.register("job_detail", job_page)
nav.register("returns", returns_page)
nav.register("import_data", import_page)

if role == "officer":
    pages = [officer_home_page, companies_page, job_page, returns_page, import_page, principal_home_page]
elif role == "principal":
    pages = [principal_home_page, companies_page, job_page, returns_page, import_page]
else:
    pages = [client_home_page]

pg = st.navigation(pages, position="sidebar")
pg.run()
