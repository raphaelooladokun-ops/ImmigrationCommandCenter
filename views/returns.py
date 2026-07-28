import datetime as dt

import pandas as pd
import streamlit as st
from sqlalchemy.orm import joinedload

from lib import nav
from lib.chrome import sidebar_chrome
from lib.db import session_scope, new_id
from lib.forms import understudy_form, expatriate_form, dependant_form
from lib.models import Company, MonthlyReturn, QuotaPosition, Expatriate
from lib.monthly_return import build_return_pack
from lib.theme import inject_css, fmt_date, permit_type_label


def _render_delta_section(session, company_id: str):
    """§9 step 2 / Task 1b — quick register edits without leaving the return
    flow: add/remove understudy, update CERPAC/passport, mark a deletion,
    add a dependant. All facts are still validated on save (lib/validation)."""
    positions = session.query(QuotaPosition).filter(QuotaPosition.company_id == company_id).order_by(QuotaPosition.role).all()
    expats = session.query(Expatriate).options(joinedload(Expatriate.dependants)).filter(
        Expatriate.company_id == company_id, Expatriate.status != "deleted"
    ).order_by(Expatriate.full_name).all()

    tab1, tab2, tab3 = st.tabs(["Understudies", "Expatriates (CERPAC/passport/deletion)", "Dependants"])

    with tab1:
        if not positions:
            st.caption("No quota positions on this company yet.")
        else:
            pos_label = st.selectbox("Quota position", [p.role for p in positions], key="delta_pos_select")
            pos = next(p for p in positions if p.role == pos_label)
            for u in pos.understudies:
                uc1, uc2 = st.columns([4, 1])
                uc1.write(f"{u.full_name} — *{u.qualification or ''}*")
                if uc2.button("Remove", key=f"delta_rm_understudy_{u.id}"):
                    session.delete(u)
                    st.rerun()
            if understudy_form(session, pos.id, key_prefix=f"delta_new_understudy_{pos.id}"):
                st.rerun()

    with tab2:
        if not expats:
            st.caption("No expatriates on this company yet.")
        else:
            expat_label = st.selectbox("Expatriate", [e.full_name for e in expats], key="delta_expat_select")
            expat = next(e for e in expats if e.full_name == expat_label)
            position_choices = {"— none / unassigned —": None} | {p.role: p.id for p in positions}
            if expatriate_form(session, company_id, position_choices, expatriate=expat, key_prefix=f"delta_edit_expat_{expat.id}"):
                st.rerun()

    with tab3:
        if not expats:
            st.caption("No expatriates on this company yet.")
        else:
            expat_label2 = st.selectbox("Expatriate", [e.full_name for e in expats], key="delta_dep_expat_select")
            expat2 = next(e for e in expats if e.full_name == expat_label2)
            for d in expat2.dependants:
                if d.status == "deleted":
                    continue
                st.write(f"- {d.full_name} ({d.relationship_})")
            if dependant_form(session, expat2.id, key_prefix=f"delta_new_dependant_{expat2.id}"):
                st.rerun()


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
        "Permit": permit_type_label(r["permit_type"]), "Granted": fmt_date(r["granted_date"]), "Expiry": fmt_date(r["expiry_date"]),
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

        st.markdown("#### Step 1 — apply this month's changes")
        st.caption("Add/remove an understudy, update a CERPAC/passport, mark a deletion, or add a dependant — right here, before generating.")
        _render_delta_section(session, mr.company_id)

        st.markdown("#### Step 2 — this month's facts")
        with st.form("facts_form"):
            fc1, fc2, fc3 = st.columns(3)
            senior = fc1.number_input("Nigerians — senior", min_value=0, value=mr.nigerian_senior_count)
            middle = fc2.number_input("Nigerians — middle", min_value=0, value=mr.nigerian_middle_count)
            junior = fc3.number_input("Nigerians — junior", min_value=0, value=mr.nigerian_junior_count)
            sig_name = st.text_input("Signatory name", value=mr.signatory_name or "")
            sig_pos = st.text_input("Signatory position", value=mr.signatory_position or "")
            if st.form_submit_button("Save facts"):
                mr.nigerian_senior_count = senior
                mr.nigerian_middle_count = middle
                mr.nigerian_junior_count = junior
                mr.signatory_name = sig_name or None
                mr.signatory_position = sig_pos or None
                st.rerun()

        st.markdown("#### Step 3 — generate")
        if st.button("Generate return", type="primary"):
            pack = build_return_pack(session, mr.company_id, mr.month, _facts_from(mr))
            mr.generated_at = dt.datetime.utcnow()
            st.session_state[f"pack_{mr.id}"] = pack

        pack = st.session_state.get(f"pack_{mr.id}")
        if pack:
            _render_pack(pack)

            st.markdown("#### Step 4 — file")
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
