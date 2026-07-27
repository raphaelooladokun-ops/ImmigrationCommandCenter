import datetime as dt

import pandas as pd
import streamlit as st

from lib import nav
from lib.chrome import sidebar_chrome
from lib.db import session_scope, new_id
from lib.models import Company, MonthlyReturn
from lib.monthly_return import build_return_pack
from lib.theme import inject_css, fmt_date


def _facts_from(mr) -> dict:
    return {
        "nigerian_senior_count": mr.nigerian_senior_count,
        "nigerian_middle_count": mr.nigerian_middle_count,
        "nigerian_junior_count": mr.nigerian_junior_count,
        "signatory_name": mr.signatory_name,
        "signatory_position": mr.signatory_position,
    }


def _render_pack(pack: dict):
    if pack["validation_flags"]:
        st.markdown("#### Validation flags")
        for f in pack["validation_flags"]:
            if f["severity"] == "error":
                st.error(f["message"])
            else:
                st.warning(f["message"])

    st.markdown("#### Sheet 1 — Quota Utilization")
    df1 = pd.DataFrame([{
        "#": r["sn"], "Role": r["role"], "Effective": fmt_date(r["effective_date"]), "Yrs": r["years_validity"],
        "Utilized": "Yes" if r["number_utilized"] else "No",
        "Expiry": "PUR" if r["is_pur"] else fmt_date(r["expiry_date"]),
        "Filling": f"{r['filling_expatriate']['name']} ({r['filling_expatriate']['qualification'] or '—'})" if r["filling_expatriate"] else "—",
        "Understudies": ", ".join(u["name"] for u in r["understudies"]) or "—",
    } for r in pack["quota_utilization"]])
    st.dataframe(df1, use_container_width=True, hide_index=True)

    st.markdown("#### Sheet 2 — Visa / CERPAC Information")
    df2 = pd.DataFrame([{
        "#": r["sn"] or "", "Name": r["name"], "Sex": r["sex"] or "—", "Nationality": r["nationality"] or "—",
        "Passport": r["passport_no"] or "—", "e-CERPAC": r["ecerpac_no"] or "—", "Position": r["position"],
        "Permit": r["permit_type"] or "—", "Granted": fmt_date(r["granted_date"]), "Expiry": fmt_date(r["expiry_date"]),
    } for r in pack["visa_cerpac"]])
    st.dataframe(df2, use_container_width=True, hide_index=True)

    st.markdown("#### Sheet 3 — Summary")
    c1, c2, c3, c4 = st.columns(4)
    pb = pack["summary"]["permit_breakdown"]
    c1.metric("RP Form A", pb["RP_A"])
    c1.metric("RP Form B", pb["RP_B"])
    c2.metric("TWP", pb["TWP"])
    c2.metric("Visitor", pb["VISITOR"])
    q = pack["summary"]["quota"]
    c3.metric("Granted", q["granted"])
    c3.metric("Utilized", q["utilized"])
    c3.metric("Non-utilized", q["non_utilized"])
    n = pack["summary"]["nigerians"]
    c4.metric("Nigerians total", n["total"], help=f"Senior {n['senior']} · Middle {n['middle']} · Junior {n['junior']}")
    st.caption(f"Signatory: {pack['summary']['signatory_name'] or '—'} — {pack['summary']['signatory_position'] or '—'}")


def _render_return_detail(return_id: str):
    with session_scope() as session:
        mr = session.get(MonthlyReturn, return_id)
        if not mr:
            st.error("Return not found")
            return

        if st.button("← All returns"):
            nav.go("returns", company_id=mr.company_id)

        c1, c2 = st.columns([4, 1])
        c1.markdown(f'<h1 class="icc-title" style="font-size:1.4rem;">Monthly Return — {mr.month}</h1>', unsafe_allow_html=True)
        c2.markdown(f"**{mr.status.upper()}**")

        is_draft = mr.status == "draft"

        if mr.status == "filed":
            st.caption(f"Filed {fmt_date(mr.filed_at.date()) if mr.filed_at else ''} — frozen. This is exactly what was submitted.")
            if mr.snapshot_json:
                _render_pack(mr.snapshot_json)
            return

        st.markdown("#### Step 1 — this month's facts (delta capture)")
        with st.form("facts_form"):
            fc1, fc2, fc3 = st.columns(3)
            senior = fc1.number_input("Nigerians — senior", min_value=0, value=mr.nigerian_senior_count)
            middle = fc2.number_input("Nigerians — middle", min_value=0, value=mr.nigerian_middle_count)
            junior = fc3.number_input("Nigerians — junior", min_value=0, value=mr.nigerian_junior_count)
            sig_name = st.text_input("Signatory name", value=mr.signatory_name or "")
            sig_pos = st.text_input("Signatory position", value=mr.signatory_position or "")
            st.caption("Understudy changes, new CERPAC/passport numbers, and deletions are applied directly on the company's register (Companies → this company) before generating.")
            if st.form_submit_button("Save facts"):
                mr.nigerian_senior_count = senior
                mr.nigerian_middle_count = middle
                mr.nigerian_junior_count = junior
                mr.signatory_name = sig_name or None
                mr.signatory_position = sig_pos or None
                st.rerun()

        st.markdown("#### Step 2 — generate")
        if st.button("Generate return", type="primary"):
            pack = build_return_pack(session, mr.company_id, mr.month, _facts_from(mr))
            mr.generated_at = dt.datetime.utcnow()
            st.session_state[f"pack_{mr.id}"] = pack

        pack = st.session_state.get(f"pack_{mr.id}")
        if pack:
            _render_pack(pack)

            st.markdown("#### Step 3 — file")
            error_flags = [f for f in pack["validation_flags"] if f["severity"] == "error"]
            if st.button("Mark filed", type="primary"):
                if error_flags and not st.session_state.get(f"force_{mr.id}"):
                    st.session_state[f"show_force_{mr.id}"] = True
                else:
                    mr.status = "filed"
                    mr.filed_at = dt.datetime.utcnow()
                    mr.generated_at = dt.datetime.utcnow()
                    mr.snapshot_json = pack
                    st.rerun()
            if st.session_state.get(f"show_force_{mr.id}"):
                st.error("Validation errors must be resolved before filing:")
                for f in error_flags:
                    st.write(f"⛔ {f['message']}")
                if st.button("File anyway", type="secondary"):
                    mr.status = "filed"
                    mr.filed_at = dt.datetime.utcnow()
                    mr.generated_at = dt.datetime.utcnow()
                    mr.snapshot_json = pack
                    st.rerun()


def _render_returns_list(company_id: str):
    with session_scope() as session:
        company = session.get(Company, company_id)
        if not company:
            st.error("Company not found")
            return

        if st.button("← Back to company"):
            nav.go("companies", company_id=company_id)

        st.markdown(f'<h1 class="icc-title" style="font-size:1.4rem;">Monthly Returns — {company.name}</h1>', unsafe_allow_html=True)

        st.markdown("#### Start / open a monthly return")
        c1, c2 = st.columns([2, 1])
        month = c1.text_input("Month (YYYY-MM)", value=dt.date.today().strftime("%Y-%m"))
        if c2.button("Open", type="primary"):
            existing = session.query(MonthlyReturn).filter(MonthlyReturn.company_id == company_id, MonthlyReturn.month == month).first()
            if not existing:
                prev = session.query(MonthlyReturn).filter(MonthlyReturn.company_id == company_id).order_by(MonthlyReturn.month.desc()).first()
                existing = MonthlyReturn(
                    id=new_id(), company_id=company_id, month=month,
                    nigerian_senior_count=prev.nigerian_senior_count if prev else 0,
                    nigerian_middle_count=prev.nigerian_middle_count if prev else 0,
                    nigerian_junior_count=prev.nigerian_junior_count if prev else 0,
                    signatory_name=prev.signatory_name if prev else None,
                    signatory_position=prev.signatory_position if prev else None,
                )
                session.add(existing)
                session.flush()
            nav.go("returns", return_id=existing.id)

        st.markdown("#### History")
        returns = session.query(MonthlyReturn).filter(MonthlyReturn.company_id == company_id).order_by(MonthlyReturn.month.desc()).all()
        for r in returns:
            rc1, rc2, rc3 = st.columns([2, 1, 1])
            rc1.write(f"**{r.month}**")
            rc2.write(r.status)
            if rc3.button("Open", key=f"open_return_{r.id}"):
                nav.go("returns", return_id=r.id)
        if not returns:
            st.caption("No returns yet.")


def render():
    inject_css()
    sidebar_chrome()

    return_id = nav.qp("return_id")
    company_id = nav.qp("company_id")

    if return_id:
        _render_return_detail(return_id)
    elif company_id:
        _render_returns_list(company_id)
    else:
        st.info("Open a company's Monthly Returns from the Companies page.")
