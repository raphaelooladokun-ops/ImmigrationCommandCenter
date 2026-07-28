import streamlit as st
from sqlalchemy.orm import joinedload

from lib import nav
from lib.chrome import sidebar_chrome
from lib.db import session_scope, new_id
from lib.derived import check_quota_gate, check_itf_gate, check_nsitf_gate
from lib.job_types import JOB_TYPES, STAGE_SEQUENCE, NSITF_GATE_ENABLED
from lib.models import Job, DocItem, JobStageEvent, Expatriate, QuotaPosition
from lib.serialize import serialize_job
from lib.theme import inject_css, pill_html, STAGE_LABELS


def _stage_tracker(track: str, current_stage: str):
    sequence = STAGE_SEQUENCE[track]
    is_query = current_stage == "query"
    current_idx = sequence.index(current_stage) if current_stage in sequence else -1

    cols = st.columns(len(sequence))
    for i, stage in enumerate(sequence):
        done = not is_query and i < current_idx
        active = not is_query and i == current_idx
        color = "#1ABC9C" if done else ("#0A2540" if active else "#dce3ea")
        text_color = "white" if (done or active) else "#6b7c93"
        with cols[i]:
            st.markdown(
                f"""<div style="text-align:center;">
                <div style="width:26px;height:26px;border-radius:50%;background:{color};color:{text_color};
                display:flex;align-items:center;justify-content:center;margin:0 auto 4px;font-weight:700;font-size:0.8rem;">{i+1}</div>
                <div style="font-size:0.72rem;font-weight:{700 if active else 400};color:{'#0A2540' if active else '#5b6b7e'};">{STAGE_LABELS.get(stage, stage)}</div>
                </div>""",
                unsafe_allow_html=True,
            )
    if is_query:
        st.markdown(pill_html("renewal_due", "Looped back — in Query"), unsafe_allow_html=True)


def render():
    inject_css()
    sidebar_chrome()

    job_id = nav.qp("job_id")
    if not job_id:
        st.error("No job selected.")
        return

    with session_scope() as session:
        job = session.get(Job, job_id, options=[
            joinedload(Job.doc_items),
            joinedload(Job.company),
            joinedload(Job.expatriate).joinedload(Expatriate.quota_position),
            joinedload(Job.quota_position),
        ])
        if not job:
            st.error("Job not found")
            return

        sj = serialize_job(job)
        config = JOB_TYPES[job.job_type]

        if st.button("← Back to company"):
            nav.go("companies", company_id=job.company_id)

        c1, c2 = st.columns([4, 1])
        with c1:
            st.markdown(f'<h1 class="icc-title" style="font-size:1.4rem;">{sj["job_type_label"]}</h1>', unsafe_allow_html=True)
            st.caption(sj["subject_name"])
        with c2:
            st.markdown(pill_html(sj["urgency"]), unsafe_allow_html=True)

        for g in sj["gates"]:
            st.error(f"⚠ {g['message']}")

        st.markdown("#### Stage tracker")
        _stage_tracker(config.track, job.stage)

        sequence = STAGE_SEQUENCE[config.track]
        b1, b2, b3 = st.columns(3)
        with b1:
            can_advance = sequence.index(job.stage) < len(sequence) - 1 if job.stage in sequence else False
            if st.button("Advance to next stage", type="primary", disabled=not can_advance):
                blocked = False
                if job.stage == "document_collection":
                    if config.quota_gate and job.expatriate and job.expatriate.quota_position:
                        g = check_quota_gate(job.expatriate.quota_position.expiry_date, job.expatriate.quota_position.is_pur)
                        if g.blocked:
                            st.error(g.message)
                            blocked = True
                    if config.itf_gate and not blocked:
                        g = check_itf_gate(job.company.itf_status, True)
                        if g.blocked:
                            st.error(g.message)
                            blocked = True
                    if config.nsitf_gate and not blocked:
                        g = check_nsitf_gate(job.company.nsitf_status, NSITF_GATE_ENABLED)
                        if g.blocked:
                            st.error(g.message)
                            blocked = True
                if not blocked:
                    idx = sequence.index(job.stage)
                    next_stage = sequence[idx + 1]
                    job.stage = next_stage
                    session.add(JobStageEvent(id=new_id(), job_id=job.id, stage=next_stage))
                    import datetime as dt
                    if next_stage == "portal_upload" and not job.submitted_at:
                        job.submitted_at = dt.datetime.utcnow()
                    if next_stage == "approval":
                        job.approved_at = dt.datetime.utcnow()
                    st.rerun()
        with b2:
            if config.track == "quota" and job.stage == "ministry_review":
                if st.button("Send to Query"):
                    job.stage = "query"
                    session.add(JobStageEvent(id=new_id(), job_id=job.id, stage="query"))
                    st.rerun()
        with b3:
            if job.stage == "query":
                if st.button("Resume from Query"):
                    job.stage = "document_collection"
                    session.add(JobStageEvent(id=new_id(), job_id=job.id, stage="document_collection"))
                    st.rerun()

        st.markdown("#### Checklist")
        st.progress(min(sj["readiness_pct"], 100) / 100, text=f"{sj['readiness_pct']}% ready")
        for doc in job.doc_items:
            dc1, dc2 = st.columns([3, 1])
            with dc1:
                received = st.checkbox(doc.name, value=doc.received, key=f"doc_recv_{doc.id}")
                if received != doc.received:
                    doc.received = received
                    st.rerun()
            with dc2:
                waiting = st.checkbox("waiting on client", value=doc.waiting_on_client, key=f"doc_wait_{doc.id}")
                if waiting != doc.waiting_on_client:
                    doc.waiting_on_client = waiting
                    st.rerun()

        st.markdown("#### Query / rejection notes")
        nc1, nc2 = st.columns(2)
        with nc1:
            st.markdown("**Query note**")
            query_note = st.text_area("Query note", value=job.query_note or "", label_visibility="collapsed", placeholder="Ministry query — what came back, what's needed…", key="query_note_input")
        with nc2:
            st.markdown("**Rejection note**")
            rejection_note = st.text_area("Rejection note", value=job.rejection_note or "", label_visibility="collapsed", placeholder="Reason for rejection, if any…", key="rejection_note_input")
        if st.button("Save notes"):
            job.query_note = query_note or None
            job.rejection_note = rejection_note or None
            st.rerun()
