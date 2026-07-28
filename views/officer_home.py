import streamlit as st
from sqlalchemy.orm import joinedload

from lib import nav
from lib.auth import current_user
from lib.chrome import sidebar_chrome, show_sample_data
from lib.db import session_scope
from lib.models import Job, Company, Expatriate
from lib.serialize import serialize_job
from lib.theme import inject_css, pill_html, fmt_date


def _load_jobs(session, company_scope: str | None, include_sample: bool):
    q = session.query(Job).join(Company).options(
        joinedload(Job.doc_items),
        joinedload(Job.company),
        joinedload(Job.expatriate).joinedload(Expatriate.quota_position),
        joinedload(Job.quota_position),
    )
    if company_scope:
        q = q.filter(Job.company_id == company_scope)
    if not include_sample:
        q = q.filter(Company.is_sample.is_(False))
    return [serialize_job(j) for j in q.all()]


def _job_card(j):
    blocked_html = '<div style="color:var(--red);font-weight:700;font-size:0.78rem;">⚠ Gate blocked</div>' if j["blocked"] else ""
    st.markdown(
        f"""
        <div class="icc-card">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:0.5rem;">
            <div>
              <div style="font-weight:700;">{j['subject_name']}</div>
              <div style="font-size:0.8rem;color:#5b6b7e;font-weight:700;">{j['job_type_label']} · {j['company'].name}</div>
            </div>
            {pill_html(j['urgency'])}
          </div>
          <div style="margin-top:0.5rem;display:flex;align-items:center;gap:0.5rem;">
            <div style="flex:1;height:8px;border-radius:999px;background:#e1e6ec;overflow:hidden;">
              <div style="width:{min(j['readiness_pct'],100)}%;height:100%;background:{'#1ABC9C' if j['readiness_pct']>=90 else ('#F5C518' if j['readiness_pct']>=60 else '#E24B4A')};"></div>
            </div>
            <span style="font-size:0.8rem;font-weight:700;min-width:34px;text-align:right;">{j['readiness_pct']}%</span>
          </div>
          <div style="display:flex;justify-content:space-between;margin-top:0.35rem;font-size:0.78rem;color:#5b6b7e;">
            <span>Expiry: {fmt_date(j['expiry_for_display'])}</span>
          </div>
          {blocked_html}
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Open →", key=f"open_job_{j['id']}", use_container_width=True):
        nav.go("job_detail", job_id=j["id"])


def render():
    inject_css()
    sidebar_chrome()
    user = current_user()

    st.markdown('<h1 class="icc-title" style="font-size:1.7rem;">Triage</h1>', unsafe_allow_html=True)

    with session_scope() as session:
        company_scope = user["company_id"] if user["role"] == "client" else None
        jobs = _load_jobs(session, company_scope, show_sample_data())

        buckets = {
            "not_ready_expiring": [j for j in jobs if j["quadrant"] == "not_ready_expiring"],
            "ready_due": [j for j in jobs if j["quadrant"] == "ready_due"],
            "not_ready_time_left": [j for j in jobs if j["quadrant"] == "not_ready_time_left"],
            "ready_not_due": [j for j in jobs if j["quadrant"] == "ready_not_due"],
        }

        red_count = len(buckets["not_ready_expiring"])
        if red_count:
            st.markdown(
                f'<span class="icc-redcell-badge">{red_count} job{"s" if red_count != 1 else ""} need escalation now</span>',
                unsafe_allow_html=True,
            )

        st.write("")
        col1, col2 = st.columns(2)
        quadrant_meta = [
            ("not_ready_expiring", "Not ready & expiring", "Escalate — overstay risk", col1),
            ("ready_due", "Ready & due", "Submit now", col2),
            ("not_ready_time_left", "Not ready — time left", "Chase documents", col1),
            ("ready_not_due", "Ready — not due", "File when the window opens", col2),
        ]
        for key, title, hint, col in quadrant_meta:
            with col:
                st.markdown(f"#### {title}  \n<span style='font-size:0.8rem;color:#5b6b7e;'>{hint} · {len(buckets[key])}</span>", unsafe_allow_html=True)
                if not buckets[key]:
                    st.caption("Nothing here.")
                for j in buckets[key]:
                    _job_card(j)
                st.write("")
