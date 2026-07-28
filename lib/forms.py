"""Reusable create+edit forms for every entity. Each function renders a
form (pre-filled when `obj` is given) and, on submit, creates or mutates
the ORM object in-place. All dates are real date pickers — never free
text. Returns True the run the form was successfully saved.
"""

import streamlit as st

from lib.db import new_id
from lib.models import Company, QuotaPosition, Expatriate, Dependant, Understudy
from lib.theme import PERMIT_LABELS
from lib.validation import validate_expatriate, validate_dependant

CERT_STATUSES = ["active", "expired", "none"]
PERMIT_TYPES = ["RP_A", "RP_B", "TWP", "VISITOR"]
QUOTA_STATUSES = ["active", "vacated_not_freed", "freed"]
QUOTA_STATUS_LABELS = {"active": "Active", "vacated_not_freed": "Vacated, not freed", "freed": "Freed"}
PERSON_STATUSES = ["active", "awaiting", "deleted"]
PERSON_STATUS_LABELS = {"active": "Active", "awaiting": "Awaiting", "deleted": "Deleted"}
RELATIONSHIPS = ["spouse", "minor", "dependant parent"]


def _permit_index(value):
    return PERMIT_TYPES.index(value) + 1 if value in PERMIT_TYPES else 0


def company_form(session, company=None, key_prefix="company_new"):
    """Create/edit a Company. Returns True if it was saved this run."""
    is_edit = company is not None
    with st.form(key_prefix, clear_on_submit=not is_edit):
        name = st.text_input("Company name *", value=company.name if is_edit else "")
        c1, c2 = st.columns(2)
        rc = c1.text_input("RC number", value=(company.rc_number or "") if is_edit else "")
        biz = c2.text_input("Business type", value=(company.business_type or "") if is_edit else "")
        addr = st.text_area("Full address", value=(company.full_address or "") if is_edit else "")

        st.markdown("**Feeder certificates**")
        c3, c4 = st.columns(2)
        with c3:
            itf_status = st.selectbox(
                "ITF status", CERT_STATUSES,
                index=CERT_STATUSES.index(company.itf_status) if is_edit else 2, key=f"{key_prefix}_itf_status",
            )
            itf_expiry = st.date_input("ITF expiry", value=company.itf_expiry if is_edit else None, key=f"{key_prefix}_itf_expiry")
        with c4:
            nsitf_status = st.selectbox(
                "NSITF status", CERT_STATUSES,
                index=CERT_STATUSES.index(company.nsitf_status) if is_edit else 2, key=f"{key_prefix}_nsitf_status",
            )
            nsitf_expiry = st.date_input("NSITF expiry", value=company.nsitf_expiry if is_edit else None, key=f"{key_prefix}_nsitf_expiry")

        submitted = st.form_submit_button("Save changes" if is_edit else "Create company", type="primary")

    if not submitted:
        return False
    if not name.strip():
        st.error("Company name is required.")
        return False

    if is_edit:
        company.name, company.rc_number, company.business_type, company.full_address = name, rc or None, biz or None, addr or None
        company.itf_status, company.itf_expiry = itf_status, itf_expiry
        company.nsitf_status, company.nsitf_expiry = nsitf_status, nsitf_expiry
    else:
        session.add(Company(
            id=new_id(), name=name, rc_number=rc or None, business_type=biz or None, full_address=addr or None,
            itf_status=itf_status, itf_expiry=itf_expiry, nsitf_status=nsitf_status, nsitf_expiry=nsitf_expiry,
        ))
    return True


def quota_position_form(session, company_id, position=None, key_prefix="position_new"):
    is_edit = position is not None
    with st.form(key_prefix, clear_on_submit=not is_edit):
        role = st.text_input("Role *", value=position.role if is_edit else "")
        c1, c2 = st.columns(2)
        quota_ref = c1.text_input("Quota ref", value=(position.quota_ref or "") if is_edit else "")
        is_pur = c2.checkbox("PUR (Permanent Until Reviewed — no expiry clock)", value=position.is_pur if is_edit else False)
        c3, c4 = st.columns(2)
        effective_date = c3.date_input("Effective date", value=position.effective_date if is_edit else None, key=f"{key_prefix}_eff")
        expiry_date = c4.date_input("Expiry date", value=position.expiry_date if is_edit else None, key=f"{key_prefix}_exp", disabled=is_pur)
        status = st.selectbox(
            "Status", QUOTA_STATUSES, index=QUOTA_STATUSES.index(position.status) if is_edit else 0,
            format_func=lambda s: QUOTA_STATUS_LABELS[s], key=f"{key_prefix}_status",
        )
        submitted = st.form_submit_button("Save changes" if is_edit else "Add quota position", type="primary")

    if not submitted:
        return False
    if not role.strip():
        st.error("Role is required.")
        return False

    if is_edit:
        position.role, position.quota_ref = role, quota_ref or None
        position.effective_date, position.expiry_date = effective_date, (None if is_pur else expiry_date)
        position.is_pur, position.status = is_pur, status
    else:
        session.add(QuotaPosition(
            id=new_id(), company_id=company_id, role=role, quota_ref=quota_ref or None,
            effective_date=effective_date, expiry_date=None if is_pur else expiry_date, is_pur=is_pur, status=status,
        ))
    return True


def understudy_form(session, quota_position_id, understudy=None, key_prefix="understudy_new"):
    is_edit = understudy is not None
    with st.form(key_prefix, clear_on_submit=not is_edit):
        name = st.text_input("Full name *", value=understudy.full_name if is_edit else "")
        qual = st.text_input("Qualification", value=(understudy.qualification or "") if is_edit else "")
        submitted = st.form_submit_button("Save" if is_edit else "Add understudy", type="primary")

    if not submitted:
        return False
    if not name.strip():
        st.error("Full name is required.")
        return False

    if is_edit:
        understudy.full_name, understudy.qualification = name, qual or None
    else:
        session.add(Understudy(id=new_id(), quota_position_id=quota_position_id, full_name=name, qualification=qual or None))
    return True


def expatriate_form(session, company_id, position_choices: dict, expatriate=None, key_prefix="expatriate_new"):
    """position_choices: {label: quota_position_id_or_None}."""
    is_edit = expatriate is not None
    labels = list(position_choices.keys())
    current_label = next((lbl for lbl, pid in position_choices.items() if is_edit and pid == expatriate.quota_position_id), labels[0] if labels else None)

    with st.form(key_prefix, clear_on_submit=not is_edit):
        full_name = st.text_input("Full name *", value=expatriate.full_name if is_edit else "")
        c1, c2 = st.columns(2)
        qualification = c1.text_input("Qualification", value=(expatriate.qualification or "") if is_edit else "")
        sex = c2.selectbox("Sex", ["MALE", "FEMALE"], index=(0 if (not is_edit or expatriate.sex != "FEMALE") else 1))
        c3, c4 = st.columns(2)
        dob = c3.date_input("Date of birth", value=expatriate.date_of_birth if is_edit else None, key=f"{key_prefix}_dob")
        nationality = c4.text_input("Nationality", value=(expatriate.nationality or "") if is_edit else "")
        position_label = st.selectbox("Quota position", labels, index=labels.index(current_label) if current_label in labels else 0) if labels else None

        st.markdown("**Passport**")
        c5, c6 = st.columns(2)
        passport_no = c5.text_input("Passport number", value=(expatriate.passport_no or "") if is_edit else "")
        passport_expiry = c6.date_input("Passport expiry", value=expatriate.passport_expiry if is_edit else None, key=f"{key_prefix}_ppexp")

        st.markdown("**CERPAC**")
        c7, c8, c9 = st.columns(3)
        ecerpac_no = c7.text_input("e-CERPAC number", value=(expatriate.ecerpac_no or "") if is_edit else "")
        aliens_reg_no = c8.text_input("Aliens reg. number", value=(expatriate.aliens_reg_no or "") if is_edit else "")
        biometric_no = c9.text_input("Biometric number", value=(expatriate.biometric_no or "") if is_edit else "")
        c10, c11, c12 = st.columns(3)
        permit_type = c10.selectbox("Permit type", [""] + PERMIT_TYPES, index=_permit_index(expatriate.permit_type if is_edit else None), format_func=lambda v: PERMIT_LABELS.get(v, "—"))
        cerpac_granted = c11.date_input("CERPAC granted", value=expatriate.cerpac_granted_date if is_edit else None, key=f"{key_prefix}_grant")
        cerpac_expiry = c12.date_input("CERPAC expiry", value=expatriate.cerpac_expiry_date if is_edit else None, key=f"{key_prefix}_exp")

        c13, c14 = st.columns(2)
        place_town = c13.text_input("Place/town", value=(expatriate.place_town or "") if is_edit else "")
        status = c14.selectbox(
            "Status", PERSON_STATUSES, index=PERSON_STATUSES.index(expatriate.status) if is_edit else 0,
            format_func=lambda s: PERSON_STATUS_LABELS[s],
        ) if is_edit else "active"

        submitted = st.form_submit_button("Save changes" if is_edit else "Add expatriate", type="primary")

    if not submitted:
        return False
    if not full_name.strip():
        st.error("Full name is required.")
        return False

    quota_position_id = position_choices.get(position_label) if labels else None
    fields = dict(
        full_name=full_name, qualification=qualification or None, sex=sex, date_of_birth=dob, nationality=nationality or None,
        passport_no=passport_no or None, passport_expiry=passport_expiry,
        ecerpac_no=ecerpac_no or None, aliens_reg_no=aliens_reg_no or None, biometric_no=biometric_no or None,
        permit_type=permit_type or None, cerpac_granted_date=cerpac_granted, cerpac_expiry_date=cerpac_expiry,
        place_town=place_town or None, quota_position_id=quota_position_id,
    )
    if is_edit:
        for k, v in fields.items():
            setattr(expatriate, k, v)
        expatriate.status = status
    else:
        session.add(Expatriate(id=new_id(), company_id=company_id, **fields))

    for msg in validate_expatriate(passport_no, ecerpac_no):
        st.toast(f"⚠️ {full_name}: {msg}", icon="⚠️")
    return True


def dependant_form(session, expatriate_id, dependant=None, key_prefix="dependant_new"):
    is_edit = dependant is not None
    with st.form(key_prefix, clear_on_submit=not is_edit):
        full_name = st.text_input("Full name *", value=dependant.full_name if is_edit else "")
        relationship = st.selectbox(
            "Relationship", RELATIONSHIPS,
            index=RELATIONSHIPS.index(dependant.relationship_) if is_edit and dependant.relationship_ in RELATIONSHIPS else 0,
        )
        c1, c2 = st.columns(2)
        passport_no = c1.text_input("Passport number", value=(dependant.passport_no or "") if is_edit else "")
        passport_expiry = c2.date_input("Passport expiry", value=dependant.passport_expiry if is_edit else None, key=f"{key_prefix}_ppexp")
        c3, c4, c5 = st.columns(3)
        ecerpac_no = c3.text_input(
            "e-CERPAC no. (principal-XXX-001 style)", value=(dependant.ecerpac_no or "") if is_edit else "",
        )
        permit_type = c4.selectbox("Permit type", [""] + PERMIT_TYPES, index=_permit_index(dependant.permit_type if is_edit else None), format_func=lambda v: PERMIT_LABELS.get(v, "—"))
        status = c5.selectbox(
            "Status", PERSON_STATUSES, index=PERSON_STATUSES.index(dependant.status) if is_edit else 0,
            format_func=lambda s: PERSON_STATUS_LABELS[s],
        ) if is_edit else "active"
        c6, c7 = st.columns(2)
        granted_date = c6.date_input("Granted date", value=dependant.granted_date if is_edit else None, key=f"{key_prefix}_grant")
        expiry_date = c7.date_input("Expiry date", value=dependant.expiry_date if is_edit else None, key=f"{key_prefix}_exp")

        submitted = st.form_submit_button("Save changes" if is_edit else "Add dependant", type="primary")

    if not submitted:
        return False
    if not full_name.strip():
        st.error("Full name is required.")
        return False

    fields = dict(
        full_name=full_name, relationship_=relationship, passport_no=passport_no or None, passport_expiry=passport_expiry,
        ecerpac_no=ecerpac_no or None, permit_type=permit_type or None, granted_date=granted_date, expiry_date=expiry_date,
    )
    if is_edit:
        for k, v in fields.items():
            setattr(dependant, k, v)
        dependant.status = status
    else:
        session.add(Dependant(id=new_id(), expatriate_id=expatriate_id, **fields))

    for msg in validate_dependant(passport_no, granted_date, expiry_date):
        st.toast(f"⚠️ {full_name}: {msg}", icon="⚠️")
    return True
