"""Job type registry (§4). Single source of truth for checklists, tracks,
gate flags and portal targets. Flip a flag here rather than rebuilding —
e.g. NSITF or the EAS portal migration (§8, §12).
"""

from dataclasses import dataclass, field


@dataclass
class JobTypeConfig:
    label: str
    track: str  # "cerpac" | "quota"
    subject_type: str  # "company" | "quota_position" | "expatriate"
    checklist: list[str]
    quota_gate: bool = False  # §7 — block progress if linked quota position has <6mo validity
    itf_gate: bool = False  # §8 — block progress if company ITF cert is not active
    nsitf_gate: bool = False  # §8 — wired but off by default
    portal_target: str = "NIS"
    auto_satisfy_returns: bool = False  # §4 — "last 3 months" item auto-satisfies from filed MonthlyReturns


JOB_TYPES: dict[str, JobTypeConfig] = {
    "cerpac_renewal": JobTypeConfig(
        label="CERPAC Renewal",
        track="cerpac",
        subject_type="expatriate",
        checklist=[
            "Passport Biodata", "CV", "Certificate", "EQ Approval", "Employment Letter",
            "Acceptance Letter", "Immigration Responsibility Letter", "Board Resolution (MD positions)",
            "Current CERPAC", "Passport Photograph", "Payment Receipt", "Biometrics", "Approval",
        ],
        quota_gate=True,
        portal_target="NIS",
    ),
    "regularization": JobTypeConfig(
        label="Regularization (STR first-timer)",
        track="cerpac",
        subject_type="expatriate",
        checklist=[
            "Passport Biodata", "CV", "Certificate", "EQ Approval", "Employment Letter",
            "Acceptance Letter", "Immigration Responsibility Letter", "Board Resolution (MD positions)",
            "Entry Stamp", "Passport Photograph", "Payment Receipt", "Biometrics", "Approval",
        ],
        portal_target="NIS",
    ),
    "out_of_country": JobTypeConfig(
        label="Out of Country (OOC)",
        track="cerpac",
        subject_type="expatriate",
        checklist=[
            "Passport Biodata", "CV", "Certificate", "EQ Approval", "Employment Letter",
            "Acceptance Letter", "Immigration Responsibility Letter", "Board Resolution (MD)",
            "Payment Receipt", "Biometrics", "Approval",
        ],
        portal_target="NIS",
    ),
    "dependant_cerpac": JobTypeConfig(
        label="Dependant CERPAC",
        track="cerpac",
        subject_type="expatriate",
        checklist=[
            "Application Letter", "Principal CERPAC", "Dependant Passport", "Passport Photo",
            "Marriage Certificate", "Birth Certificate", "Endorsement Page (children)",
            "Immigration Responsibility Letter", "Letter of Consent", "Payment", "Biometrics", "Approval",
        ],
        portal_target="NIS",
    ),
    "business_permit": JobTypeConfig(
        label="Business Permit",
        track="quota",
        subject_type="company",
        checklist=[
            "Application Letter", "CAC Certificate of Incorporation", "CAC Status Report",
            "Memorandum & Articles", "Tax Clearance Certificate", "Company Profile",
            "Bank Reference", "CCI/Capital Importation", "Lease Agreement",
        ],
        portal_target="FMI",
    ),
    "establishment_grant": JobTypeConfig(
        label="Establishment Grant (first quota)",
        track="quota",
        subject_type="company",
        checklist=[
            "Application Letter", "Business Permit", "Tax Clearance",
            "Proposed Annual Salary of Expatriates", "Status Report", "Tenancy Agreement",
            "Certificate of Capital Importation", "Certificate of Incorporation",
            "Memorandum & Articles", "Lease Agreement", "Company Profile", "Proposed Training Programme",
        ],
        itf_gate=True,
        nsitf_gate=True,
        portal_target="FMI",
    ),
    "additional_grant": JobTypeConfig(
        label="Additional Grant",
        track="quota",
        subject_type="company",
        checklist=[
            "Application Letter", "Business Permit", "Tax Clearance", "Training Programme",
            "List of Nigerian Understudies", "List of Nigerian Senior Staff",
            "Current Audited Financial Statement", "ITF Compliance Certificate",
            "Copy of Quota Approval to be renewed",
        ],
        itf_gate=True,
        nsitf_gate=True,
        portal_target="FMI",
    ),
    "quota_renewal": JobTypeConfig(
        label="Quota Renewal",
        track="quota",
        subject_type="quota_position",
        checklist=[
            "Application Letter", "Business Permit", "Tax Clearance", "Current Tax Clearance",
            "Expatriate Quota Returns (last 3 months)", "Training Programme",
            "List of Nigerian Understudies", "List of Nigerian Senior Staff",
            "Current Audited Financial Statement", "ITF Compliance Certificate",
            "Copy of Quota Approval to be renewed",
        ],
        itf_gate=True,
        nsitf_gate=True,
        portal_target="FMI",
        auto_satisfy_returns=True,
    ),
    "deletion": JobTypeConfig(
        label="Deletion",
        track="quota",
        subject_type="expatriate",
        checklist=[
            "Application Letter", "Resignation/Termination Letter or Death Certificate",
            "Passport Biodata", "CERPAC", "Exit Evidence (air ticket)",
        ],
        portal_target="NIS",
    ),
    "monthly_quota_returns": JobTypeConfig(
        label="Monthly Quota Returns",
        track="quota",
        subject_type="company",
        checklist=[],
        portal_target="FMI",
    ),
}

STAGE_SEQUENCE: dict[str, list[str]] = {
    "cerpac": ["document_collection", "portal_upload", "payment", "biometrics", "approval"],
    # ministry_review can branch to query, which loops back to document_collection (§6).
    "quota": ["document_collection", "portal_upload", "ministry_review", "approval"],
}

# §8 — NSITF gate is modelled identically to ITF but wired OFF. Flip this one
# flag when it starts biting; per-job-type nsitf_gate flags are already in place.
NSITF_GATE_ENABLED = False
