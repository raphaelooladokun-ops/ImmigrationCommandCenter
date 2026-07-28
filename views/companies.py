import pandas as pd
import streamlit as st
from sqlalchemy.orm import joinedload

from lib import nav
from lib.chrome import sidebar_chrome, show_sample_data
from lib.db import session_scope, new_id
from lib.forms import company_form, quota_position_form, understudy_form, expatriate_form, dependant_form
from lib.job_types import JOB_TYPES
from lib.models import Company, QuotaPosition, Expatriate, Understudy, Dependant, Job, DocItem, JobStageEvent
from lib.serialize import serialize_quota_position, serialize_expatriate, serialize_dependant
from lib.theme import inject_css, pill_html, fmt_date, urgency_label, stage_label, cert_status_pill, permit_type_label


def _create_job(session, job_type: str, company_id: str, quota_position_id: str | None, expatriate_id: str | None):
    config = JOB_TYPES[job_type]
    filed_count = 0
    if config.auto_satisfy_returns:
        from lib.models import MonthlyReturn
        filed_count = session.query(MonthlyReturn).filter(
            MonthlyReturn.company_id == company_id, MonthlyReturn.status == "filed"
        ).count()

    job = Job(
        id=new_id(),
        job_type=job_type,
        subject_type=config.subject_type,
        company_id=company_id,
        quota_position_id=quota_position_id,
        expatriate_id=expatriate_id,
        portal_target=config.portal_target,
        stage="document_collection",
    )
    session.add(job)
    for name in config.checklist:
        received = config.auto_satisfy_returns and name == "Expatriate Quota Returns (last 3 months)" and filed_count >= 3
        session.add(DocItem(
            id=new_id(), job_id=job.id, name=name, received=received,
            remark=f"Auto-satisfied — {filed_count} filed monthly returns on record." if received else None,
        ))
    session.add(JobStageEvent(id=new_id(), job_id=job.id, stage="document_collection"))
    return job


def _render_company_list():
    st.markdown('<h1 class="icc-title" style="font-size:1.7rem;">Companies</h1>', unsafe_allow_html=True)

    with st.expander("+ New company"):
        with session_scope() as session:
            if company_form(session, key_prefix="new_company"):
                st.rerun()

    with session_scope() as session:
        all_companies = session.query(Company).order_by(Company.name).all()
        visible = all_companies if show_sample_data() else [c for c in all_companies if not c.is_sample]

        for c in visible:
            col1, col2 = st.columns([4, 1])
            with col1:
                sample_badge = ' <span class="icc-pill icc-neutral">Sample</span>' if c.is_sample else ""
                st.markdown(
                    f"""<div class="icc-card"><div style="font-weight:700;">{c.name}{sample_badge}</div>
                    <div style="font-size:0.8rem;color:#5b6b7e;">{c.business_type or ''} {('· ' + c.rc_number) if c.rc_number else ''}</div></div>""",
                    unsafe_allow_html=True,
                )
            with col2:
                st.markdown(cert_status_pill(c.itf_status, "ITF"), unsafe_allow_html=True)
                if st.button("Open", key=f"open_co_{c.id}", use_container_width=True):
                    nav.go("companies", company_id=c.id)

        sample_companies = [c for c in all_companies if c.is_sample]
        with st.expander("🧪 Sample data (for sales demos — synthetic, never real client data)"):
            if sample_companies:
                for c in sample_companies:
                    st.write(f"- {c.name}")
                st.caption("Use the sidebar checkbox to hide it from lists, or clear it permanently below.")
                confirm = st.checkbox("I understand this permanently deletes the Sample company set.")
                if st.button("Clear sample data", disabled=not confirm):
                    for c in sample_companies:
                        session.delete(c)
                    st.rerun()
            else:
                st.caption("No Sample data present.")
                if st.button("Reload Sample data"):
                    from seed import seed as ensure_sample_data
                    ensure_sample_data()
                    st.rerun()


def _render_company_detail(company_id: str):
    with session_scope() as session:
        company = session.get(Company, company_id, options=[
            joinedload(Company.quota_positions).joinedload(QuotaPosition.expatriates),
            joinedload(Company.quota_positions).joinedload(QuotaPosition.understudies),
            joinedload(Company.expatriates).joinedload(Expatriate.dependants),
            joinedload(Company.expatriates).joinedload(Expatriate.quota_position),
        ])
        if not company:
            st.error("Company not found")
            return

        if st.button("← All companies"):
            nav.go("companies")

        top1, top2 = st.columns([3, 1])
        with top1:
            sample_badge = ' <span class="icc-pill icc-neutral">Sample</span>' if company.is_sample else ""
            st.markdown(f'<h1 class="icc-title" style="font-size:1.5rem;">{company.name}{sample_badge}</h1>', unsafe_allow_html=True)
            st.caption(f"{company.business_type or ''} · {company.full_address or ''}")
        with top2:
            st.markdown(cert_status_pill(company.itf_status, "ITF"), unsafe_allow_html=True)
            if st.button("Monthly Returns →"):
                nav.go("returns", company_id=company.id)

        with st.expander("Edit company"):
            if company_form(session, company=company, key_prefix=f"edit_company_{company.id}"):
                st.success("Saved.")
                st.rerun()

        positions = [serialize_quota_position(p) for p in sorted(company.quota_positions, key=lambda p: p.role)]
        expats = [serialize_expatriate(e) for e in sorted(company.expatriates, key=lambda e: e.full_name)]

        st.markdown("#### Quota Positions")
        if positions:
            df = pd.DataFrame([{
                "Role": p["role"],
                "Quota Ref": p["quota_ref"] or "—",
                "Effective": fmt_date(p["effective_date"]),
                "Expiry": "PUR" if p["is_pur"] else fmt_date(p["expiry_date"]),
                "Status": urgency_label(p["urgency"]),
                "Filling": p["filled_by"]["full_name"] if p["filled_by"] else "vacant",
                "Understudies": len(p["understudies"]),
            } for p in positions])
            event = st.dataframe(
                df, use_container_width=True, hide_index=True,
                on_select="rerun", selection_mode="single-row", key="positions_df",
            )
            if event.selection.rows:
                nav.go("companies", position_id=positions[event.selection.rows[0]]["id"])
        else:
            st.caption("No quota positions yet.")

        with st.expander("+ Add quota position"):
            if quota_position_form(session, company.id, key_prefix=f"new_position_{company.id}"):
                st.rerun()

        st.markdown("#### Expatriates")
        for e in expats:
            with st.container(border=True):
                c1, c2, c3 = st.columns([3, 1, 1])
                with c1:
                    st.markdown(f"**{e['full_name']}**  \n<span style='font-size:0.8rem;color:#5b6b7e;'>{e['quota_position'].role if e['quota_position'] else '—'} · {e['nationality']} · {e['ecerpac_no'] or '—'}</span>", unsafe_allow_html=True)
                with c2:
                    st.markdown(pill_html(e["urgency"], urgency_label(e["urgency"])), unsafe_allow_html=True)
                    st.caption(f"exp {fmt_date(e['cerpac_expiry_date'])}")
                with c3:
                    if st.button("Open", key=f"open_expat_{e['id']}", use_container_width=True):
                        nav.go("companies", expatriate_id=e["id"])
                if e["dependants"]:
                    for d in e["dependants"]:
                        st.markdown(
                            f"<div style='padding-left:1rem;font-size:0.82rem;display:flex;justify-content:space-between;'>"
                            f"<span>{d.full_name} <span style='color:#5b6b7e;'>({d.relationship_})</span></span>"
                            f"<span style='color:#5b6b7e;'>exp {fmt_date(d.expiry_date)}</span></div>",
                            unsafe_allow_html=True,
                        )

        with st.expander("+ Add expatriate"):
            position_choices = {"— none / unassigned —": None} | {f"{p['role']} ({p['quota_ref'] or 'no ref'})": p["id"] for p in positions}
            if expatriate_form(session, company.id, position_choices, key_prefix=f"new_expat_{company.id}"):
                st.rerun()

        st.markdown("#### New job")
        subject_kind = st.radio("Subject", ["Company", "Quota position", "Expatriate"], horizontal=True, key="new_job_subject_kind")
        if subject_kind == "Company":
            options = {company.name: company.id}
            valid_types = {k: v for k, v in JOB_TYPES.items() if v.subject_type == "company"}
        elif subject_kind == "Quota position":
            options = {f"{p['role']} ({p['quota_ref'] or 'no ref'})": p["id"] for p in positions}
            valid_types = {k: v for k, v in JOB_TYPES.items() if v.subject_type == "quota_position"}
        else:
            options = {e["full_name"]: e["id"] for e in expats}
            valid_types = {k: v for k, v in JOB_TYPES.items() if v.subject_type == "expatriate"}

        col_a, col_b, col_c = st.columns([2, 2, 1])
        with col_a:
            subject_label = st.selectbox("Subject", list(options.keys()), key="new_job_subject", label_visibility="collapsed") if options else None
        with col_b:
            job_type = st.selectbox("Job type", list(valid_types.keys()), format_func=lambda k: valid_types[k].label, key="new_job_type", label_visibility="collapsed") if valid_types else None
        with col_c:
            if st.button("Create job", type="primary", use_container_width=True) and subject_label and job_type:
                with session_scope() as session2:
                    _create_job(
                        session2, job_type, company.id,
                        quota_position_id=options[subject_label] if subject_kind == "Quota position" else None,
                        expatriate_id=options[subject_label] if subject_kind == "Expatriate" else None,
                    )
                st.rerun()

        st.markdown("#### Jobs")
        jobs = session.query(Job).options(joinedload(Job.doc_items), joinedload(Job.expatriate), joinedload(Job.quota_position)).filter(Job.company_id == company.id).all()
        if jobs:
            from lib.serialize import serialize_job
            sjobs = [serialize_job(j) for j in jobs]
            jdf = pd.DataFrame([{
                "Type": j["job_type_label"], "Subject": j["subject_name"], "Stage": stage_label(j["stage"]),
                "Readiness": f"{j['readiness_pct']}%", "Blocked": "⚠" if j["blocked"] else "",
            } for j in sjobs])
            jevent = st.dataframe(jdf, use_container_width=True, hide_index=True, on_select="rerun", selection_mode="single-row", key="jobs_df")
            if jevent.selection.rows:
                nav.go("job_detail", job_id=sjobs[jevent.selection.rows[0]]["id"])
        else:
            st.caption("No jobs yet.")


def _render_position_detail(position_id: str):
    with session_scope() as session:
        pos = session.get(QuotaPosition, position_id, options=[
            joinedload(QuotaPosition.understudies), joinedload(QuotaPosition.expatriates), joinedload(QuotaPosition.company),
        ])
        if not pos:
            st.error("Position not found")
            return
        if st.button("← Back to company"):
            nav.go("companies", company_id=pos.company_id)

        sp = serialize_quota_position(pos)
        st.markdown(f'<h1 class="icc-title" style="font-size:1.4rem;">{pos.role}</h1>', unsafe_allow_html=True)
        st.markdown(pill_html(sp["urgency"], urgency_label(sp["urgency"])), unsafe_allow_html=True)
        st.write("")
        c1, c2 = st.columns(2)
        c1.write(f"**Quota ref:** {pos.quota_ref or '—'}")
        c1.write(f"**Effective:** {fmt_date(pos.effective_date)}")
        c2.write(f"**Expiry:** {'PUR — no clock' if pos.is_pur else fmt_date(pos.expiry_date)}")
        c2.write(f"**Utilized:** {'Yes — ' + sp['filled_by']['full_name'] if sp['filled_by'] else 'No'}")

        with st.expander("Edit position"):
            if quota_position_form(session, pos.company_id, position=pos, key_prefix=f"edit_position_{pos.id}"):
                st.success("Saved.")
                st.rerun()

        st.markdown("#### Nigerian understudies")
        for u in pos.understudies:
            uc1, uc2, uc3 = st.columns([3, 1, 1])
            uc1.write(f"{u.full_name} — *{u.qualification or ''}*")
            with uc2:
                with st.expander("Edit"):
                    if understudy_form(session, pos.id, understudy=u, key_prefix=f"edit_understudy_{u.id}"):
                        st.rerun()
            if uc3.button("Remove", key=f"rm_understudy_{u.id}"):
                session.delete(u)
                st.rerun()

        with st.expander("+ Add understudy"):
            if understudy_form(session, pos.id, key_prefix=f"new_understudy_{pos.id}"):
                st.rerun()


def _render_expatriate_detail(expatriate_id: str):
    with session_scope() as session:
        expat = session.get(Expatriate, expatriate_id, options=[
            joinedload(Expatriate.dependants), joinedload(Expatriate.quota_position),
        ])
        if not expat:
            st.error("Expatriate not found")
            return
        if st.button("← Back to company"):
            nav.go("companies", company_id=expat.company_id)

        se = serialize_expatriate(expat)
        st.markdown(f'<h1 class="icc-title" style="font-size:1.4rem;">{expat.full_name}</h1>', unsafe_allow_html=True)
        st.caption(f"{expat.quota_position.role if expat.quota_position else '—'} · {expat.nationality} · {expat.qualification or ''}")
        st.markdown(pill_html(se["urgency"], urgency_label(se["urgency"])), unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        c1.write(f"**Passport:** {expat.passport_no} (exp {fmt_date(expat.passport_expiry)})")
        c1.write(f"**e-CERPAC:** {expat.ecerpac_no}")
        c1.write(f"**CERPAC granted:** {fmt_date(expat.cerpac_granted_date)}")
        c2.write(f"**CERPAC expiry:** {fmt_date(expat.cerpac_expiry_date)}")
        c2.write(f"**Permit type:** {permit_type_label(expat.permit_type)}")
        c2.write(f"**Place/town:** {expat.place_town or '—'}")

        if se["quota_gate"] and se["quota_gate"].blocked:
            st.error(f"⚠ {se['quota_gate'].message}")

        positions = session.query(QuotaPosition).filter(QuotaPosition.company_id == expat.company_id).order_by(QuotaPosition.role).all()
        position_choices = {"— none / unassigned —": None} | {f"{p.role} ({p.quota_ref or 'no ref'})": p.id for p in positions}
        with st.expander("Edit expatriate"):
            if expatriate_form(session, expat.company_id, position_choices, expatriate=expat, key_prefix=f"edit_expat_{expat.id}"):
                st.success("Saved.")
                st.rerun()

        st.markdown("#### Dependants")
        for d in expat.dependants:
            sd = serialize_dependant(d)
            dc1, dc2 = st.columns([3, 1])
            dc1.write(f"{d.full_name} ({d.relationship_})")
            dc2.markdown(pill_html(sd["urgency"], urgency_label(sd["urgency"])) + f" <span style='font-size:0.78rem;color:#5b6b7e;'>exp {fmt_date(d.expiry_date)}</span>", unsafe_allow_html=True)
            with st.expander(f"Edit {d.full_name}"):
                if dependant_form(session, expat.id, dependant=d, key_prefix=f"edit_dependant_{d.id}"):
                    st.rerun()

        with st.expander("+ Add dependant"):
            if dependant_form(session, expat.id, key_prefix=f"new_dependant_{expat.id}"):
                st.rerun()


def render():
    inject_css()
    sidebar_chrome()

    position_id = nav.qp("position_id")
    expatriate_id = nav.qp("expatriate_id")
    company_id = nav.qp("company_id")

    if position_id:
        _render_position_detail(position_id)
    elif expatriate_id:
        _render_expatriate_detail(expatriate_id)
    elif company_id:
        _render_company_detail(company_id)
    else:
        _render_company_list()
