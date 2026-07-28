"""Shared field-level validation — used both at save time in the create/edit
forms (immediate, non-blocking feedback) and by the monthly return generator
(§9's "flag before allowing Filed"). Keeping one set of rules means the two
never drift apart.
"""

import datetime as dt


def check_passport_no(passport_no: str | None) -> str | None:
    if not passport_no or not passport_no.strip():
        return "passport number is blank."
    return None


def check_ecerpac_no(ecerpac_no: str | None) -> str | None:
    if not ecerpac_no or not ecerpac_no.strip():
        return "e-CERPAC number is missing or malformed."
    if "await" in ecerpac_no.lower():
        return "e-CERPAC number is missing or malformed (AWAITING)."
    return None


def check_permit_dates(granted_date: dt.date | None, expiry_date: dt.date | None) -> str | None:
    if not granted_date or not expiry_date:
        return "missing permit dates."
    return None


def check_understudies(understudy_count: int) -> str | None:
    if understudy_count == 0:
        return "quota position has no understudy listed."
    return None


def validate_expatriate(passport_no, ecerpac_no) -> list[str]:
    return [m for m in (check_passport_no(passport_no), check_ecerpac_no(ecerpac_no)) if m]


def validate_dependant(passport_no, granted_date, expiry_date) -> list[str]:
    return [m for m in (check_passport_no(passport_no), check_permit_dates(granted_date, expiry_date)) if m]
