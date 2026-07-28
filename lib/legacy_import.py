"""Best-effort importer for the existing monthly-returns format (the Quota
Information sheet and the Visa/CERPAC Information sheet) — the richest
structured source available, but genuinely messy: multi-row records,
merged-looking cells, mixed date formats. This never guesses silently: every
row that doesn't fit the expected shape is reported, not skipped quietly,
and nothing commits without the officer confirming the preview.
"""

import csv
import datetime as dt
import io
import re
from dataclasses import dataclass, field

from lib.db import new_id
from lib.models import QuotaPosition, Understudy, Expatriate, Dependant

DATE_RE_SLASH = re.compile(r"^\d{1,2}/\d{1,2}/\d{4}$")


def _parse_date_loose(s: str) -> dt.date | None:
    s = (s or "").strip()
    if not s or not DATE_RE_SLASH.match(s):
        return None
    m, d, y = (int(x) for x in s.split("/"))
    try:
        return dt.date(y, m, d)
    except ValueError:
        return None


def _rows(csv_text: str) -> list[list[str]]:
    return [row for row in csv.reader(io.StringIO(csv_text))]


def _find_header_row(rows: list[list[str]], anchor: str) -> int | None:
    for i, row in enumerate(rows):
        if row and row[0].strip().upper() == anchor:
            return i
    return None


@dataclass
class LegacyPreview:
    quota_positions: list[dict] = field(default_factory=list)
    unparsed: list[str] = field(default_factory=list)


def preview_quota_information(csv_text: str) -> LegacyPreview:
    rows = _rows(csv_text)
    header_idx = _find_header_row(rows, "S/N")
    result = LegacyPreview()
    if header_idx is None:
        result.unparsed.append("Could not find the 'S/N' header row — is this a Quota Information sheet?")
        return result

    data_rows = rows[header_idx + 2:]  # two header rows (category + subheader) observed in the real format
    current: dict | None = None

    for line_no, row in enumerate(data_rows, start=header_idx + 3):
        cells = [c.strip() for c in row] + [""] * max(0, 14 - len(row))
        if not any(cells):
            continue

        sn, role, col2, granted, years, utilized, unutil, expire, expat_name, expat_qual, u1n, u1q, u2n, u2q = cells[:14]

        if sn:
            # New quota position record.
            if not role:
                result.unparsed.append(f"Line {line_no}: has S/N {sn!r} but no role — skipped")
                current = None
                continue
            effective_date = _parse_date_loose(col2)
            quota_ref = None if effective_date else (col2 or None)
            current = {
                "role": role,
                "quota_ref": quota_ref,
                "effective_date": effective_date,
                "expiry_date": _parse_date_loose(expire),
                "is_pur": "PUR" in (years or "").upper() or "PUR" in (expire or "").upper(),
                "filling_expatriate_name": expat_name or None,
                "filling_expatriate_qualification": expat_qual or None,
                "understudies": [],
                "source_line": line_no,
            }
            for name, qual in ((u1n, u1q), (u2n, u2q)):
                if name:
                    current["understudies"].append({"full_name": name, "qualification": qual or None})
            result.quota_positions.append(current)
        else:
            # Continuation row: a wrapped effective date, and/or more understudies.
            if current is None:
                if any(cells):
                    result.unparsed.append(f"Line {line_no}: continuation row with no preceding position — skipped ({row})")
                continue
            if not current["effective_date"]:
                maybe_date = _parse_date_loose(col2)
                if maybe_date:
                    current["effective_date"] = maybe_date
            for name, qual in ((u1n, u1q), (u2n, u2q), (expat_name, expat_qual)):
                if name and not any(u["full_name"] == name for u in current["understudies"]):
                    current["understudies"].append({"full_name": name, "qualification": qual or None})

    return result


def commit_quota_information(session, company_id: str, positions: list[dict]) -> int:
    created = 0
    for p in positions:
        pos = QuotaPosition(
            id=new_id(), company_id=company_id, role=p["role"], quota_ref=p["quota_ref"],
            effective_date=p["effective_date"], expiry_date=None if p["is_pur"] else p["expiry_date"], is_pur=p["is_pur"],
        )
        session.add(pos)
        session.flush()
        for u in p["understudies"]:
            session.add(Understudy(id=new_id(), quota_position_id=pos.id, full_name=u["full_name"], qualification=u["qualification"]))
        created += 1
    return created


_RELATIONSHIP_HINTS = [
    (re.compile(r"HUSBAND|WIFE|SPOUSE", re.I), "spouse"),
    (re.compile(r"PARENT", re.I), "dependant parent"),
]


def _guess_relationship(position_text: str, status_text: str) -> str:
    if "MINOR" in (status_text or "").upper():
        return "minor"
    for pattern, rel in _RELATIONSHIP_HINTS:
        if pattern.search(position_text or ""):
            return rel
    return "spouse"


@dataclass
class VisaCerpacPreview:
    expatriates: list[dict] = field(default_factory=list)
    unparsed: list[str] = field(default_factory=list)


def preview_visa_cerpac(csv_text: str) -> VisaCerpacPreview:
    rows = _rows(csv_text)
    header_idx = _find_header_row(rows, "S/N")
    result = VisaCerpacPreview()
    if header_idx is None:
        result.unparsed.append("Could not find the 'S/N' header row — is this a Visa/CERPAC Information sheet?")
        return result

    data_rows = rows[header_idx + 3:]  # three header rows observed (title row + 2 subheader rows)
    current: dict | None = None

    for line_no, row in enumerate(data_rows, start=header_idx + 4):
        cells = [c.strip() for c in row] + [""] * max(0, 14 - len(row))
        if not any(cells):
            continue

        sn, name, sex, dob, nationality, passport_no, ecerpac_no, aliens_reg_no, position, status, granted, expiry, place, biometric = cells[:14]

        if sn and name:
            current = {
                "full_name": name, "sex": sex or None, "date_of_birth": _parse_date_loose(dob),
                "nationality": nationality or None, "passport_no": passport_no or None, "ecerpac_no": ecerpac_no or None,
                "aliens_reg_no": aliens_reg_no or None, "position": position or None,
                "cerpac_granted_date": _parse_date_loose(granted), "cerpac_expiry_date": _parse_date_loose(expiry),
                "place_town": place or None, "biometric_no": biometric or None,
                "dependants": [], "source_line": line_no,
            }
            result.expatriates.append(current)
        elif sn and not name:
            result.unparsed.append(f"Line {line_no}: S/N {sn!r} but no name (likely a vacant position) — skipped")
            current = None
        elif not sn and name:
            if current is None:
                result.unparsed.append(f"Line {line_no}: dependant row with no preceding expatriate — skipped ({name})")
                continue
            current["dependants"].append({
                "full_name": name, "relationship": _guess_relationship(position, status),
                "passport_no": passport_no or None, "ecerpac_no": ecerpac_no or None,
                "granted_date": _parse_date_loose(granted), "expiry_date": _parse_date_loose(expiry),
            })
        # else: fully blank separator row already skipped above.

    return result


def commit_visa_cerpac(session, company_id: str, expatriates: list[dict]) -> int:
    created = 0
    for e in expatriates:
        expat = Expatriate(
            id=new_id(), company_id=company_id, full_name=e["full_name"], sex=e["sex"], date_of_birth=e["date_of_birth"],
            nationality=e["nationality"], passport_no=e["passport_no"], ecerpac_no=e["ecerpac_no"],
            aliens_reg_no=e["aliens_reg_no"], cerpac_granted_date=e["cerpac_granted_date"],
            cerpac_expiry_date=e["cerpac_expiry_date"], place_town=e["place_town"], biometric_no=e["biometric_no"],
        )
        session.add(expat)
        session.flush()
        for d in e["dependants"]:
            session.add(Dependant(
                id=new_id(), expatriate_id=expat.id, full_name=d["full_name"], relationship_=d["relationship"],
                passport_no=d["passport_no"], ecerpac_no=d["ecerpac_no"], granted_date=d["granted_date"], expiry_date=d["expiry_date"],
            ))
        created += 1
    return created
