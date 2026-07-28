"""Clean CSV templates matching the register — filled in once, imported
safely, instead of trying to parse the existing broken spreadsheets."""

import csv
import io

TEMPLATES = {
    "companies": {
        "columns": ["name", "rc_number", "business_type", "full_address", "itf_status", "itf_expiry", "nsitf_status", "nsitf_expiry"],
        "example": ["Acme Nigeria Ltd", "RC-123456", "Oil & Gas Services", "12 Marina Road, Lagos", "active", "2027-01-15", "none", ""],
        "notes": "itf_status/nsitf_status: active, expired, or none. Dates as YYYY-MM-DD, blank if unknown.",
    },
    "quota_positions": {
        "columns": ["company_name", "role", "quota_ref", "effective_date", "expiry_date", "is_pur", "status"],
        "example": ["Acme Nigeria Ltd", "Managing Director", "Q25-0001", "2025-01-15", "2027-01-14", "false", "active"],
        "notes": "company_name must exactly match a company already in the register (or being imported in the same batch). is_pur: true/false. status: active, vacated_not_freed, or freed.",
    },
    "expatriates": {
        "columns": [
            "company_name", "quota_position_role", "full_name", "qualification", "sex", "date_of_birth", "nationality",
            "passport_no", "passport_expiry", "ecerpac_no", "aliens_reg_no", "biometric_no", "permit_type",
            "cerpac_granted_date", "cerpac_expiry_date", "place_town",
        ],
        "example": [
            "Acme Nigeria Ltd", "Managing Director", "John Smith", "B.Eng", "MALE", "1980-03-04", "British",
            "P1234567", "2029-06-01", "AB260900011", "", "", "RP_A", "2026-01-01", "2027-01-01", "Lagos",
        ],
        "notes": "quota_position_role blank = unassigned. permit_type: RP_A, RP_B, TWP, or VISITOR. Dates as YYYY-MM-DD.",
    },
    "dependants": {
        "columns": [
            "full_name", "expatriate_full_name", "company_name", "relationship", "passport_no", "passport_expiry",
            "ecerpac_no", "permit_type", "granted_date", "expiry_date",
        ],
        "example": ["Jane Smith", "John Smith", "Acme Nigeria Ltd", "spouse", "P7654321", "2029-06-01", "AB260900011-001", "RP_B", "2026-01-01", "2027-01-01"],
        "notes": "full_name is the dependant's own name. expatriate_full_name is the principal they belong to. relationship: spouse, minor, or dependant parent. company_name disambiguates expatriates with the same name across companies.",
    },
    "understudies": {
        "columns": ["company_name", "quota_position_role", "full_name", "qualification"],
        "example": ["Acme Nigeria Ltd", "Managing Director", "Chidi Okafor", "B.Sc"],
        "notes": "",
    },
}


def build_template_csv(entity: str) -> bytes:
    spec = TEMPLATES[entity]
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(spec["columns"])
    writer.writerow(spec["example"])
    return buf.getvalue().encode("utf-8")
