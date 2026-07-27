from sqlalchemy.orm import joinedload

from lib.auth import current_user
from lib.chrome import sidebar_chrome
from lib.db import session_scope
from lib.models import Company, QuotaPosition, Expatriate, Job
from lib.serialize import serialize_quota_position, serialize_expatriate
from lib.theme import inject_css, pill_html, fmt_date

import streamlit as st


def render():
    inject_css()
    sidebar_chrome()

    user = current_user()
    company_id = user["company_id"]

    with session_scope() as session:
        company = session.get(Company, company_id, options=[
            joinedload(Company.quota_positions).joinedload(QuotaPosition.expatriates),
            joinedload(Company.expatriates).joinedload(Expatriate.quota_position),
        ])
        if not company:
            st.error("No company assigned to this account.")
            return

        st.markdown(f'<h1 class="icc-title" style="font-size:1.5rem;">{company.name}</h1>', unsafe_allow_html=True)
        st.caption(company.business_type or "")

        jobs = session.query(Job).options(joinedload(Job.doc_items), joinedload(Job.expatriate), joinedload(Job.quota_position)).filter(Job.company_id == company_id).all()
        outstanding = []
        for j in jobs:
            expiry = j.expatriate.cerpac_expiry_date if j.expatriate else (j.quota_position.expiry_date if j.quota_position else None)
            subject = j.expatriate.full_name if j.expatriate else (j.quota_position.role if j.quota_position else "")
            for d in j.doc_items:
                if d.waiting_on_client and not d.received:
                    outstanding.append({"name": d.name, "remark": d.remark, "subject": subject, "expiry": expiry})

        if outstanding:
            st.markdown("#### What we're waiting on from you")
            for o in outstanding:
                st.markdown(
                    f"""<div class="icc-card"><div style="display:flex;justify-content:space-between;">
                    <span><strong>{o['name']}</strong> <span style="color:#5b6b7e;font-size:0.85rem;">— {o['subject']}</span>
                    {f"<div style='font-size:0.78rem;color:#5b6b7e;'>{o['remark']}</div>" if o['remark'] else ''}</span>
                    <span style="font-size:0.8rem;color:#5b6b7e;">needed by {fmt_date(o['expiry'])}</span>
                    </div></div>""",
                    unsafe_allow_html=True,
                )

        positions = [serialize_quota_position(p) for p in company.quota_positions]
        expats = [serialize_expatriate(e) for e in company.expatriates]
        upcoming = [{"name": p["role"], "kind": "Quota position", "urgency": p["urgency"], "expiry": p["expiry_date"]} for p in positions if p["expiring"]]
        upcoming += [{"name": e["full_name"], "kind": "CERPAC", "urgency": e["urgency"], "expiry": e["cerpac_expiry_date"]} for e in expats if e["expiring"]]

        st.markdown("#### Upcoming expiries")
        if upcoming:
            for u in upcoming:
                c1, c2 = st.columns([3, 1])
                c1.write(f"{u['name']} ({u['kind']})")
                c2.markdown(pill_html(u["urgency"]) + f" <span style='font-size:0.78rem;color:#5b6b7e;'>{fmt_date(u['expiry'])}</span>", unsafe_allow_html=True)
        else:
            st.caption("Nothing expiring soon.")

        st.markdown("#### Your quota positions")
        for p in positions:
            c1, c2 = st.columns([3, 1])
            c1.write(p["role"])
            c2.markdown(pill_html(p["urgency"]), unsafe_allow_html=True)

        st.markdown("#### Your people")
        for e in expats:
            c1, c2 = st.columns([3, 1])
            c1.write(f"{e['full_name']} ({e['quota_position'].role if e['quota_position'] else '—'})")
            c2.markdown(pill_html(e["urgency"]), unsafe_allow_html=True)
