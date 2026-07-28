"""Safe CSV importer: parse -> preview (counts + per-row failures) -> confirm
-> commit. Never writes anything until the officer explicitly confirms.

Import in dependency order: companies, then quota_positions, then
expatriates, then dependants/understudies — cross-references are resolved
by exact-match lookup against what's already in the database.
"""

import datetime as dt
from dataclasses import dataclass, field

import pandas as pd

from lib.db import new_id
from lib.models import Company, QuotaPosition, Expatriate, Dependant, Understudy

DATE_FORMATS = ("%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y", "%m/%d/%Y")
CERT_STATUSES = {"active", "expired", "none"}
QUOTA_STATUSES = {"active", "vacated_not_freed", "freed"}
PERMIT_TYPES = {"RP_A", "RP_B", "TWP", "VISITOR"}
RELATIONSHIPS = {"spouse", "minor", "dependant parent"}


@dataclass
class ImportRow:
    row_number: int
    summary: str
    errors: list[str] = field(default_factory=list)
    action: str = "create"  # "create" | "skip" | "error"
    payload: dict | None = None
    model: type | None = None


def _s(row, col) -> str:
    v = row.get(col)
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return ""
    return str(v).strip()


def _parse_date(row, col, errors: list[str], required: bool = False):
    raw = _s(row, col)
    if not raw:
        if required:
            errors.append(f"{col} is required")
        return None
    for fmt in DATE_FORMATS:
        try:
            return dt.datetime.strptime(raw, fmt).date()
        except ValueError:
            continue
    errors.append(f"{col} is not a recognized date ({raw!r}) — use YYYY-MM-DD")
    return None


def _parse_bool(row, col) -> bool:
    return _s(row, col).lower() in ("true", "1", "yes", "y")


def _parse_choice(row, col, valid: set[str], errors: list[str], default: str | None = None, required: bool = False):
    raw = _s(row, col)
    if not raw:
        if required:
            errors.append(f"{col} is required")
        return default
    if raw not in valid:
        errors.append(f"{col} value {raw!r} is not one of {sorted(valid)}")
        return default
    return raw


def read_csv(file) -> pd.DataFrame:
    return pd.read_csv(file, dtype=str, keep_default_na=False)


def preview_companies(df: pd.DataFrame, session) -> list[ImportRow]:
    out = []
    for i, row in df.iterrows():
        errors: list[str] = []
        name = _s(row, "name")
        if not name:
            errors.append("name is required")
        itf_status = _parse_choice(row, "itf_status", CERT_STATUSES, errors, default="none")
        nsitf_status = _parse_choice(row, "nsitf_status", CERT_STATUSES, errors, default="none")
        itf_expiry = _parse_date(row, "itf_expiry", errors)
        nsitf_expiry = _parse_date(row, "nsitf_expiry", errors)

        existing = session.query(Company).filter(Company.name == name).first() if name else None
        ir = ImportRow(row_number=i + 2, summary=name or "(blank name)", errors=errors)
        if errors:
            ir.action = "error"
        elif existing:
            ir.action = "skip"
            ir.summary += " — already exists, will not be modified"
        else:
            ir.action = "create"
            ir.model = Company
            ir.payload = dict(
                id=new_id(), name=name, rc_number=_s(row, "rc_number") or None,
                business_type=_s(row, "business_type") or None, full_address=_s(row, "full_address") or None,
                itf_status=itf_status, itf_expiry=itf_expiry, nsitf_status=nsitf_status, nsitf_expiry=nsitf_expiry,
            )
        out.append(ir)
    return out


def preview_quota_positions(df: pd.DataFrame, session) -> list[ImportRow]:
    out = []
    for i, row in df.iterrows():
        errors: list[str] = []
        company_name = _s(row, "company_name")
        role = _s(row, "role")
        if not company_name:
            errors.append("company_name is required")
        if not role:
            errors.append("role is required")
        company = session.query(Company).filter(Company.name == company_name).first() if company_name else None
        if company_name and not company:
            errors.append(f"no company named {company_name!r} found — import companies first")

        is_pur = _parse_bool(row, "is_pur")
        effective_date = _parse_date(row, "effective_date", errors)
        expiry_date = _parse_date(row, "expiry_date", errors)
        status = _parse_choice(row, "status", QUOTA_STATUSES, errors, default="active")

        ir = ImportRow(row_number=i + 2, summary=f"{role} — {company_name}", errors=errors)
        if errors:
            ir.action = "error"
        else:
            ir.action = "create"
            ir.model = QuotaPosition
            ir.payload = dict(
                id=new_id(), company_id=company.id, role=role, quota_ref=_s(row, "quota_ref") or None,
                effective_date=effective_date, expiry_date=None if is_pur else expiry_date, is_pur=is_pur, status=status,
            )
        out.append(ir)
    return out


def preview_expatriates(df: pd.DataFrame, session) -> list[ImportRow]:
    out = []
    for i, row in df.iterrows():
        errors: list[str] = []
        company_name = _s(row, "company_name")
        full_name = _s(row, "full_name")
        if not company_name:
            errors.append("company_name is required")
        if not full_name:
            errors.append("full_name is required")
        company = session.query(Company).filter(Company.name == company_name).first() if company_name else None
        if company_name and not company:
            errors.append(f"no company named {company_name!r} found — import companies first")

        position_role = _s(row, "quota_position_role")
        position = None
        if position_role and company:
            position = session.query(QuotaPosition).filter(
                QuotaPosition.company_id == company.id, QuotaPosition.role == position_role
            ).first()
            if not position:
                errors.append(f"no quota position {position_role!r} found on {company_name!r} — import quota_positions first")

        permit_type = _parse_choice(row, "permit_type", PERMIT_TYPES, errors) if _s(row, "permit_type") else None
        dob = _parse_date(row, "date_of_birth", errors)
        passport_expiry = _parse_date(row, "passport_expiry", errors)
        cerpac_granted = _parse_date(row, "cerpac_granted_date", errors)
        cerpac_expiry = _parse_date(row, "cerpac_expiry_date", errors)

        ir = ImportRow(row_number=i + 2, summary=f"{full_name} — {company_name}", errors=errors)
        if errors:
            ir.action = "error"
        else:
            ir.action = "create"
            ir.model = Expatriate
            ir.payload = dict(
                id=new_id(), company_id=company.id, quota_position_id=position.id if position else None,
                full_name=full_name, qualification=_s(row, "qualification") or None, sex=_s(row, "sex") or None,
                date_of_birth=dob, nationality=_s(row, "nationality") or None,
                passport_no=_s(row, "passport_no") or None, passport_expiry=passport_expiry,
                ecerpac_no=_s(row, "ecerpac_no") or None, aliens_reg_no=_s(row, "aliens_reg_no") or None,
                biometric_no=_s(row, "biometric_no") or None, permit_type=permit_type,
                cerpac_granted_date=cerpac_granted, cerpac_expiry_date=cerpac_expiry,
                place_town=_s(row, "place_town") or None,
            )
        out.append(ir)
    return out


def preview_dependants(df: pd.DataFrame, session) -> list[ImportRow]:
    out = []
    for i, row in df.iterrows():
        errors: list[str] = []
        full_name = _s(row, "full_name")
        expat_name = _s(row, "expatriate_full_name")
        company_name = _s(row, "company_name")
        if not full_name:
            errors.append("full_name is required")
        if not expat_name:
            errors.append("expatriate_full_name is required")
        relationship = _parse_choice(row, "relationship", RELATIONSHIPS, errors, required=True)

        expat = None
        if expat_name:
            q = session.query(Expatriate).filter(Expatriate.full_name == expat_name)
            if company_name:
                q = q.join(Company).filter(Company.name == company_name)
            matches = q.all()
            if len(matches) == 1:
                expat = matches[0]
            elif len(matches) == 0:
                errors.append(f"no expatriate named {expat_name!r} found — import expatriates first")
            else:
                errors.append(f"{len(matches)} expatriates named {expat_name!r} found — add company_name to disambiguate")

        permit_type = _parse_choice(row, "permit_type", PERMIT_TYPES, errors) if _s(row, "permit_type") else None
        passport_expiry = _parse_date(row, "passport_expiry", errors)
        granted_date = _parse_date(row, "granted_date", errors)
        expiry_date = _parse_date(row, "expiry_date", errors)

        ir = ImportRow(row_number=i + 2, summary=f"{full_name} (dependant of {expat_name})", errors=errors)
        if errors:
            ir.action = "error"
        else:
            ir.action = "create"
            ir.model = Dependant
            ir.payload = dict(
                id=new_id(), expatriate_id=expat.id, full_name=full_name, relationship_=relationship,
                passport_no=_s(row, "passport_no") or None, passport_expiry=passport_expiry,
                ecerpac_no=_s(row, "ecerpac_no") or None, permit_type=permit_type,
                granted_date=granted_date, expiry_date=expiry_date,
            )
        out.append(ir)
    return out


def preview_understudies(df: pd.DataFrame, session) -> list[ImportRow]:
    out = []
    for i, row in df.iterrows():
        errors: list[str] = []
        company_name = _s(row, "company_name")
        position_role = _s(row, "quota_position_role")
        full_name = _s(row, "full_name")
        if not company_name:
            errors.append("company_name is required")
        if not position_role:
            errors.append("quota_position_role is required")
        if not full_name:
            errors.append("full_name is required")

        position = None
        if company_name and position_role:
            company = session.query(Company).filter(Company.name == company_name).first()
            if not company:
                errors.append(f"no company named {company_name!r} found")
            else:
                position = session.query(QuotaPosition).filter(
                    QuotaPosition.company_id == company.id, QuotaPosition.role == position_role
                ).first()
                if not position:
                    errors.append(f"no quota position {position_role!r} found on {company_name!r}")

        ir = ImportRow(row_number=i + 2, summary=f"{full_name} — {position_role} @ {company_name}", errors=errors)
        if errors:
            ir.action = "error"
        else:
            ir.action = "create"
            ir.model = Understudy
            ir.payload = dict(id=new_id(), quota_position_id=position.id, full_name=full_name, qualification=_s(row, "qualification") or None)
        out.append(ir)
    return out


PREVIEWERS = {
    "companies": preview_companies,
    "quota_positions": preview_quota_positions,
    "expatriates": preview_expatriates,
    "dependants": preview_dependants,
    "understudies": preview_understudies,
}


def commit_rows(session, rows: list[ImportRow]) -> int:
    created = 0
    for r in rows:
        if r.action == "create" and r.payload and r.model:
            session.add(r.model(**r.payload))
            created += 1
    return created
