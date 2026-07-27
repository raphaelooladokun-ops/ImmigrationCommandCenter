import datetime as dt

from lib.derived import (
    cerpac_urgency, quota_urgency, is_cerpac_expiring, is_quota_expiring,
    readiness_pct, readiness_level, triage_quadrant, check_quota_gate, check_itf_gate, check_nsitf_gate,
)
from lib.job_types import JOB_TYPES, NSITF_GATE_ENABLED


def serialize_quota_position(pos, today: dt.date | None = None) -> dict:
    urgency = quota_urgency(pos.expiry_date, pos.is_pur, today)
    expiring = is_quota_expiring(urgency)
    active_expat = next((e for e in pos.expatriates if e.status == "active"), None)
    return {
        "obj": pos,
        "id": pos.id,
        "role": pos.role,
        "quota_ref": pos.quota_ref,
        "effective_date": pos.effective_date,
        "expiry_date": pos.expiry_date,
        "is_pur": pos.is_pur,
        "status": pos.status,
        "urgency": urgency,
        "expiring": expiring,
        "utilized": active_expat is not None,
        "filled_by": {"id": active_expat.id, "full_name": active_expat.full_name} if active_expat else None,
        "understudies": pos.understudies,
    }


def serialize_expatriate(expat, today: dt.date | None = None) -> dict:
    urgency = cerpac_urgency(expat.cerpac_expiry_date, today)
    expiring = is_cerpac_expiring(urgency)
    gate = (
        check_quota_gate(expat.quota_position.expiry_date, expat.quota_position.is_pur, today)
        if expat.quota_position else None
    )
    return {
        "obj": expat,
        "id": expat.id,
        "full_name": expat.full_name,
        "qualification": expat.qualification,
        "nationality": expat.nationality,
        "ecerpac_no": expat.ecerpac_no,
        "cerpac_expiry_date": expat.cerpac_expiry_date,
        "quota_position": expat.quota_position,
        "urgency": urgency,
        "expiring": expiring,
        "quota_gate": gate,
        "dependants": expat.dependants,
    }


def serialize_dependant(dep, today: dt.date | None = None) -> dict:
    urgency = cerpac_urgency(dep.expiry_date, today)
    return {
        "obj": dep,
        "id": dep.id,
        "full_name": dep.full_name,
        "relationship": dep.relationship_,
        "expiry_date": dep.expiry_date,
        "urgency": urgency,
        "expiring": is_cerpac_expiring(urgency),
    }


def serialize_job(job, today: dt.date | None = None) -> dict:
    config = JOB_TYPES[job.job_type]
    doc_items = job.doc_items
    required = len(doc_items)
    received = sum(1 for d in doc_items if d.received)
    pct = readiness_pct(received, required)
    readiness = readiness_level(pct)

    urgency = "upcoming"
    expiring = False
    if config.track == "cerpac":
        expiry = job.expatriate.cerpac_expiry_date if job.expatriate else None
        urgency = cerpac_urgency(expiry, today)
        expiring = is_cerpac_expiring(urgency)
    elif job.quota_position:
        urgency = quota_urgency(job.quota_position.expiry_date, job.quota_position.is_pur, today)
        expiring = is_quota_expiring(urgency)

    quadrant = triage_quadrant(pct, expiring)

    gates = []
    if config.quota_gate and job.expatriate and job.expatriate.quota_position:
        g = check_quota_gate(job.expatriate.quota_position.expiry_date, job.expatriate.quota_position.is_pur, today)
        if g.blocked:
            gates.append({"type": "quota", "message": g.message})
    if config.itf_gate and job.company:
        g = check_itf_gate(job.company.itf_status, True)
        if g.blocked:
            gates.append({"type": "itf", "message": g.message})
    if config.nsitf_gate and job.company:
        g = check_nsitf_gate(job.company.nsitf_status, NSITF_GATE_ENABLED)
        if g.blocked:
            gates.append({"type": "nsitf", "message": g.message})

    subject_name = job.expatriate.full_name if job.subject_type == "expatriate" and job.expatriate else (
        job.quota_position.role if job.quota_position else job.company.name
    )
    expiry_for_display = (
        job.expatriate.cerpac_expiry_date if config.track == "cerpac" and job.expatriate
        else (job.quota_position.expiry_date if job.quota_position else None)
    )

    return {
        "obj": job,
        "id": job.id,
        "job_type": job.job_type,
        "job_type_label": config.label,
        "track": config.track,
        "subject_type": job.subject_type,
        "subject_name": subject_name,
        "company": job.company,
        "company_id": job.company_id,
        "stage": job.stage,
        "query_note": job.query_note,
        "readiness_pct": pct,
        "readiness": readiness,
        "urgency": urgency,
        "expiring": expiring,
        "quadrant": quadrant,
        "gates": gates,
        "blocked": len(gates) > 0,
        "expiry_for_display": expiry_for_display,
        "doc_items": doc_items,
    }
