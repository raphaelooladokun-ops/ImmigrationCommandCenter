import streamlit as st
from sqlalchemy.orm import joinedload

from lib import nav
from lib.chrome import sidebar_chrome, show_sample_data
from lib.db import session_scope
from lib.models import Job, QuotaPosition, Expatriate, Company
from lib.serialize import serialize_job
from lib.theme import inject_css, pill_html, fmt_date


def render():
    inject_css()
    sidebar_chrome()

    st.markdown('<h1 class="icc-title" style="font-size:1.7rem;">Principal Oversight</h1>', unsafe_allow_html=True)

    with session_scope() as session:
        include_sample = show_sample_data()
        jobs_q = session.query(Job).join(Company).options(
            joinedload(Job.doc_items), joinedload(Job.company),
            joinedload(Job.expatriate).joinedload(Expatriate.quota_position),
            joinedload(Job.quota_position),
        )
        if not include_sample:
            jobs_q = jobs_q.filter(Company.is_sample.is_(False))
        sjobs = [serialize_job(j) for j in jobs_q.all()]
        red_cell = [j for j in sjobs if j["quadrant"] == "not_ready_expiring"]
        in_query = [j for j in sjobs if j["stage"] == "query"]

        vacated_q = session.query(QuotaPosition).join(Company).options(joinedload(QuotaPosition.company)).filter(QuotaPosition.status == "vacated_not_freed")
        if not include_sample:
            vacated_q = vacated_q.filter(Company.is_sample.is_(False))
        vacated = vacated_q.all()

        if red_cell:
            st.markdown(f'<span class="icc-redcell-badge">{len(red_cell)} red-cell across the whole book ({len(sjobs)} jobs total)</span>', unsafe_allow_html=True)

        by_company: dict[str, dict] = {}
        for j in sjobs:
            key = j["company_id"]
            entry = by_company.setdefault(key, {"name": j["company"].name, "red": 0, "total": 0})
            entry["total"] += 1
            if j["quadrant"] == "not_ready_expiring":
                entry["red"] += 1

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### By company")
            for cid, entry in sorted(by_company.items(), key=lambda kv: -kv[1]["red"]):
                cc1, cc2 = st.columns([3, 1])
                cc1.write(entry["name"])
                cc2.write(f"{entry['red']} red · {entry['total']} jobs")
                if st.button("Open", key=f"open_pcompany_{cid}"):
                    nav.go("companies", company_id=cid)

        with col2:
            st.markdown("#### Positions vacated, not freed")
            if vacated:
                for p in vacated:
                    st.write(f"{p.role} — {p.company.name}")
            else:
                st.caption("None.")

        st.markdown("#### Red-cell jobs")
        if red_cell:
            for j in red_cell:
                st.markdown(f"**{j['subject_name']}** — {j['job_type_label']} · {j['company'].name} {pill_html(j['urgency'])}", unsafe_allow_html=True)
        else:
            st.caption("None right now.")

        st.markdown("#### Jobs in Query")
        if in_query:
            for j in in_query:
                st.markdown(f"**{j['subject_name']}** — {j['job_type_label']} · {j['company'].name}", unsafe_allow_html=True)
        else:
            st.caption("None right now.")
