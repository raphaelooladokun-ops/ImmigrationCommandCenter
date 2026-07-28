"""Monthly Return generator (§9) — the flagship feature. Builds the
three-sheet NIS pack live from current register state. Nothing here is
persisted until the officer files the return (snapshot_json freezes it).
"""

import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from lib.models import Company, QuotaPosition, Expatriate
from lib.validation import check_understudies, check_passport_no, check_ecerpac_no, check_permit_dates


def _fmt_date(d: dt.date | None) -> str | None:
    return d.isoformat() if d else None


def _years_between(effective: dt.date | None, expiry: dt.date | None) -> str:
    if not effective or not expiry:
        return ""
    years = (expiry - effective).days / 365.25
    return str(round(years))


def build_return_pack(session: Session, company_id: str, month: str, facts: dict) -> dict:
    company = session.get(
        Company,
        company_id,
        options=[
            joinedload(Company.quota_positions).joinedload(QuotaPosition.understudies),
            joinedload(Company.quota_positions).joinedload(QuotaPosition.expatriates),
            joinedload(Company.expatriates).joinedload(Expatriate.dependants),
            joinedload(Company.expatriates).joinedload(Expatriate.quota_position),
        ],
    )
    if company is None:
        raise ValueError(f"Company {company_id} not found")

    positions = sorted(company.quota_positions, key=lambda p: p.created_at)
    expatriates = sorted(
        (e for e in company.expatriates if e.status != "deleted"),
        key=lambda e: e.created_at,
    )

    flags: list[dict] = []

    # ---- Sheet 1: Quota Utilization ----------------------------------------
    quota_utilization = []
    for i, pos in enumerate(positions):
        active_expats = [e for e in pos.expatriates if e.status == "active"]
        filling = active_expats[0] if active_expats else None
        utilized = filling is not None
        if (msg := check_understudies(len(pos.understudies))):
            flags.append({"severity": "warning", "message": f"{pos.role}: {msg}"})
        quota_utilization.append({
            "sn": i + 1,
            "quota_position_id": pos.id,
            "role": pos.role,
            "quota_ref": pos.quota_ref,
            "effective_date": _fmt_date(pos.effective_date),
            "number_granted": 1,
            "years_validity": "PUR" if pos.is_pur else _years_between(pos.effective_date, pos.expiry_date),
            "is_pur": pos.is_pur,
            "number_utilized": 1 if utilized else 0,
            "number_unutilized": 0 if utilized else 1,
            "expiry_date": None if pos.is_pur else _fmt_date(pos.expiry_date),
            "filling_expatriate": {"name": filling.full_name, "qualification": filling.qualification} if filling else None,
            "understudies": [{"name": u.full_name, "qualification": u.qualification} for u in pos.understudies],
        })

    # ---- Sheet 2: Visa / CERPAC information ---------------------------------
    visa_cerpac = []
    sn = 0
    for expat in expatriates:
        sn += 1
        if (msg := check_passport_no(expat.passport_no)):
            flags.append({"severity": "error", "message": f"{expat.full_name}: {msg}"})
        if (msg := check_ecerpac_no(expat.ecerpac_no)):
            flags.append({"severity": "error", "message": f"{expat.full_name}: {msg}"})
        visa_cerpac.append({
            "sn": sn,
            "person_id": expat.id,
            "person_type": "expatriate",
            "name": expat.full_name,
            "sex": expat.sex,
            "date_of_birth": _fmt_date(expat.date_of_birth),
            "nationality": expat.nationality,
            "passport_no": expat.passport_no,
            "ecerpac_no": expat.ecerpac_no,
            "aliens_reg_no": expat.aliens_reg_no,
            "position": expat.quota_position.role if expat.quota_position else "",
            "permit_type": expat.permit_type,
            "granted_date": _fmt_date(expat.cerpac_granted_date),
            "expiry_date": _fmt_date(expat.cerpac_expiry_date),
            "place_town": expat.place_town,
            "biometric_no": expat.biometric_no,
        })

        for dep in expat.dependants:
            if dep.status == "deleted":
                continue
            if (msg := check_permit_dates(dep.granted_date, dep.expiry_date)):
                flags.append({"severity": "warning", "message": f"{dep.full_name} (dependant of {expat.full_name}): {msg}"})
            if (msg := check_passport_no(dep.passport_no)):
                flags.append({"severity": "error", "message": f"{dep.full_name}: {msg}"})
            visa_cerpac.append({
                "sn": None,
                "person_id": dep.id,
                "person_type": "dependant",
                "name": dep.full_name,
                "sex": None,
                "date_of_birth": None,
                "nationality": expat.nationality,
                "passport_no": dep.passport_no,
                "ecerpac_no": dep.ecerpac_no,
                "aliens_reg_no": None,
                "position": dep.relationship_,
                "permit_type": dep.permit_type,
                "granted_date": _fmt_date(dep.granted_date),
                "expiry_date": _fmt_date(dep.expiry_date),
                "place_town": None,
                "biometric_no": None,
            })

    # ---- Sheet 3: Summary ----------------------------------------------------
    permit_breakdown = {"RP_A": 0, "RP_B": 0, "TWP": 0, "VISITOR": 0, "total": 0}
    for row in visa_cerpac:
        if row["permit_type"] in ("RP_A", "RP_B", "TWP", "VISITOR"):
            permit_breakdown[row["permit_type"]] += 1
            permit_breakdown["total"] += 1

    granted = len(positions)
    utilized = sum(1 for r in quota_utilization if r["number_utilized"] == 1)

    summary = {
        "permit_breakdown": permit_breakdown,
        "quota": {"granted": granted, "utilized": utilized, "non_utilized": granted - utilized},
        "nigerians": {
            "senior": facts["nigerian_senior_count"],
            "middle": facts["nigerian_middle_count"],
            "junior": facts["nigerian_junior_count"],
            "total": facts["nigerian_senior_count"] + facts["nigerian_middle_count"] + facts["nigerian_junior_count"],
        },
        "signatory_name": facts.get("signatory_name"),
        "signatory_position": facts.get("signatory_position"),
    }

    return {
        "company_id": company.id,
        "company_name": company.name,
        "business_type": company.business_type,
        "full_address": company.full_address,
        "month": month,
        "quota_utilization": quota_utilization,
        "visa_cerpac": visa_cerpac,
        "summary": summary,
        "validation_flags": flags,
    }
