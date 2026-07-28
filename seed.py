"""Ensures the synthetic "Sample" company set (Geeta Plastic Products +
Altius Manufacturing) and the three demo/admin login accounts exist.

Deliberately NON-DESTRUCTIVE and idempotent — safe to run any number of
times against a database that already holds real client data. It never
drops, truncates, or overwrites existing rows; it only inserts the sample
companies (flagged is_sample=True) and demo users if they aren't already
there. Real data entered through the app is never touched.

Run with: python seed.py
"""

import datetime as dt

import bcrypt

from lib.db import session_scope, new_id
from lib.migrate import run_migrations
from lib.models import (
    Company, QuotaPosition, Understudy, Expatriate, Dependant, Job, DocItem, JobStageEvent, MonthlyReturn, User,
)
from lib.monthly_return import build_return_pack

SAMPLE_COMPANY_NAME = "Geeta Plastic Products Nigeria Limited"


def d(s: str | None) -> dt.date | None:
    if not s:
        return None
    m, day, y = (int(x) for x in s.split("/"))
    return dt.date(y, m, day)


POSITION_SEEDS = [
    dict(role="Managing Director", quota_ref="B25-7727", effective_date="5/12/2026", expiry_date="8/16/2028",
         understudies=[("Olarewaju Niyi Segun", "B.Sc"), ("Sylvia Ufuoma Okoro", "B.Sc")]),
    dict(role="Business Development Manager", quota_ref=None, effective_date="11/17/2024", expiry_date="11/16/2026",
         understudies=[("Emmanuel Arthur", "B.Sc"), ("Aremu Dare Joseph", "OND")]),
    dict(role="Polymer Analyst", quota_ref=None, effective_date="11/17/2024", expiry_date="11/16/2026",
         understudies=[("Oseni Wasiu", "Diploma"), ("Olatunbosun Akeem", "Diploma")]),
    dict(role="Operation/Technical Manager", quota_ref=None, effective_date="12/17/2024", expiry_date="11/16/2026",
         understudies=[("Adekunle Ogunrinde", "BSc (Info. Tech)"), ("Confidence Mehara", "HND")]),
    dict(role="Mould Designer/Technicians", quota_ref=None, effective_date="12/10/2025", expiry_date="12/9/2027",
         understudies=[("Samson Ogundare", "HND, Mech. Engr."), ("Awotoye Abiodun", "HND"), ("Hassan Oluwayinka", "Diploma Mech")]),
    dict(role="Plastic Technologist", quota_ref=None, effective_date="11/17/2024", expiry_date="11/16/2026",
         understudies=[("Olayiwola Ramon", "OND"), ("Francis Oladipo", "OND")]),
    dict(role="Executive Director", quota_ref="MIA / B.3175/I/47", effective_date="8/7/2012", expiry_date=None,
         is_pur=True, understudies=[]),
    dict(role="System Analyst", quota_ref=None, effective_date="12/10/2025", expiry_date="12/9/2027",
         understudies=[("Blessing Essien", "B.Arts"), ("Ajuwon Catherin", "HND"), ("Olayiwola Oladipupo Oladimeji", "OND")]),
    dict(role="Plastic Technologist", quota_ref=None, effective_date="12/10/2025", expiry_date="12/9/2027", understudies=[]),
    dict(role="Quality Control Manager", quota_ref=None, effective_date="10/27/2024", expiry_date="10/26/2026", understudies=[]),
    dict(role="Plastic Technologist", quota_ref=None, effective_date="12/10/2025", expiry_date="12/9/2027",
         understudies=[("Uche Ibikunle", "BSc"), ("Obisesan Adewale", "Diploma")]),
    dict(role="Plastic Technologist", quota_ref=None, effective_date="12/10/2025", expiry_date="12/9/2027",
         understudies=[("Alex Imeh Umanah", "OND"), ("Olayiwola Oladimeji", "OND")]),
    dict(role="Operation Manager", quota_ref=None, effective_date="10/27/2024", expiry_date="10/26/2026",
         understudies=[("Iorpande Abraham", "HND"), ("Igba Theophilus", "HND")]),
    dict(role="Operation Manager", quota_ref=None, effective_date="10/27/2024", expiry_date="10/26/2026",
         understudies=[("Shaibu Muhammed", "HND"), ("Nyikyaa Michael", "HND")]),
    dict(role="IT Manager", quota_ref="B25-7727", effective_date="2/6/2026", expiry_date="1/24/2028",
         understudies=[("Joshua Anyanedum", "OND"), ("Confidence Mehara", "HND")]),
    dict(role="Technical Manager", quota_ref=None, effective_date="1/25/2024", expiry_date="1/24/2028",
         understudies=[("Oseni Wasiu", "OND"), ("Olatunbosun Akeem", "OND")]),
]

EXPAT_SEEDS = [
    dict(position_index=0, full_name="Sajnani Tony Shamdas", qualification="B. Arts", sex="MALE", dob="11/6/1974",
         nationality="Indian", passport_no="Z5674434", ecerpac_no="AOO35694", permit_type="RP_A",
         granted_date="8/8/2025", expiry_date="8/7/2027", place_town="Lagos", biometric_no="MRLAZH161219122250",
         dependants=[
             dict(full_name="Sajnani Nisha Tony", relationship="spouse", passport_no="Z5430913", permit_type="RP_B", granted_date="5/18/2025", expiry_date="5/17/2027", ecerpac_no="AO219697"),
             dict(full_name="Sajnani Yahvi Tony", relationship="minor", passport_no="U0933743", permit_type=None, granted_date=None, expiry_date=None, ecerpac_no="STAMPED"),
             dict(full_name="Jagtiani Gulab Varkha", relationship="dependant parent", passport_no="Z5671467", permit_type="RP_B", granted_date="8/8/2025", expiry_date="8/7/2027", ecerpac_no="AOO18584"),
         ]),
    dict(position_index=1, full_name="Rao Jaya Prakash", qualification="Dip. Mech Eng.", sex="MALE", dob="8/17/1967",
         nationality="Indian", passport_no="Z5652830", ecerpac_no="AB260102596", permit_type="RP_A",
         granted_date="1/23/2026", expiry_date="1/22/2027", place_town="Lagos", biometric_no="MRDLAZH161219123303",
         dependants=[
             dict(full_name="Rao Sushma Jayaprakash", relationship="spouse", passport_no="V9067694", permit_type="RP_B", granted_date=None, expiry_date=None, ecerpac_no="AO438392"),
         ]),
    dict(position_index=2, full_name="Panchal Jigar Hareshkumar", qualification="Dip. Plastic Engr.", sex="MALE", dob="10/19/1988",
         nationality="Indian", passport_no="U8737669", ecerpac_no="AB260102398", permit_type="RP_A",
         granted_date="1/22/2026", expiry_date="1/21/2027", place_town="Lagos", biometric_no=None,
         dependants=[
             dict(full_name="Panchal Urvi Jigar", relationship="spouse", passport_no="R4599175", permit_type="RP_B", granted_date="1/22/2026", expiry_date="1/21/2027", ecerpac_no="AB260102398-001"),
             dict(full_name="Panchal Viyana Jigar", relationship="minor", passport_no="AM250854", permit_type="RP_B", granted_date="1/22/2026", expiry_date="1/21/2027", ecerpac_no="AB260102398-002"),
         ]),
    dict(position_index=4, full_name="Abdul Rahman Ashraf Ali", qualification="Trade Test Cert.", sex="MALE", dob="6/10/1979",
         nationality="Indian", passport_no="N5630976", ecerpac_no="AB260202328", permit_type="RP_A",
         granted_date="2/17/2026", expiry_date="2/16/2027", place_town="Lagos", biometric_no="MRDLAZH51219063712", dependants=[]),
    dict(position_index=5, full_name="Solanki Pappu", qualification="Dip Plastic Tech", sex="MALE", dob="12/10/1994",
         nationality="Indian", passport_no="P9928096", ecerpac_no="AB260103241", permit_type="RP_A",
         granted_date="1/29/2026", expiry_date="1/28/2027", place_town="Lagos", biometric_no=None,
         dependants=[
             dict(full_name="Solanki Ravina", relationship="spouse", passport_no="X7719974", permit_type="RP_B", granted_date="7/18/2026", expiry_date="7/17/2027", ecerpac_no="AB260103241-001"),
             dict(full_name="Solanki Ojashvee", relationship="minor", passport_no="X7722753", permit_type="RP_B", granted_date="7/18/2026", expiry_date="7/17/2027", ecerpac_no="AB260103241-002"),
             dict(full_name="Solanki Avyaan", relationship="minor", passport_no="AS014774", permit_type="RP_B", granted_date="7/18/2026", expiry_date="7/17/2027", ecerpac_no="AB260103241-003"),
         ]),
    dict(position_index=7, full_name="Modi Abhishek", qualification="B.Com", sex="MALE", dob="9/23/1992",
         nationality="Indian", passport_no="Z4873261", ecerpac_no="AB260300976", permit_type="RP_A",
         granted_date="3/5/2026", expiry_date="3/4/2027", place_town="Lagos", biometric_no=None,
         dependants=[
             dict(full_name="Sinha Poushali", relationship="spouse", passport_no="Z7087097", permit_type="RP_B", granted_date="3/13/2026", expiry_date="3/12/2027", ecerpac_no="AB26300976-001"),
         ]),
    dict(position_index=10, full_name="Nikam Rakesh Pitambar", qualification="Dip. Mech Engr.", sex="MALE", dob="4/29/1996",
         nationality="Indian", passport_no="V2348998", ecerpac_no="AB251201796", permit_type="RP_A",
         granted_date="12/13/2025", expiry_date="12/14/2026", place_town="Lagos", biometric_no=None, dependants=[]),
    dict(position_index=11, full_name="Annadurai Hari Hara Sudhan", qualification="Dip. Printing Tech", sex="MALE", dob="9/14/1994",
         nationality="Indian", passport_no="W7802170", ecerpac_no="AB260603983", permit_type="RP_A",
         granted_date="6/30/2026", expiry_date="6/29/2027", place_town="Lagos", biometric_no=None,
         dependants=[
             dict(full_name="Hari Hara Sudhan Malathi", relationship="spouse", passport_no="V8886694", permit_type="RP_B", granted_date="6/30/2026", expiry_date="6/29/2027", ecerpac_no="AB260603983-001"),
             dict(full_name="Hari Hara Sudhananithra Sankari", relationship="minor", passport_no="V8886289", permit_type="RP_B", granted_date="6/30/2026", expiry_date="6/29/2027", ecerpac_no="AB260603983-002"),
         ]),
    dict(position_index=12, full_name="Concessao Assisi John Fidelis", qualification="B.Sc Math, Dip. in Elect & Elect", sex="MALE", dob="8/3/1962",
         nationality="Indian", passport_no="T9681604", ecerpac_no="AB260500032", permit_type="RP_A",
         granted_date="4/30/2026", expiry_date="4/29/2027", place_town="Lagos", biometric_no="MRDLAZH240120085255",
         dependants=[
             dict(full_name="Concessao Marita", relationship="spouse", passport_no="V2975463", permit_type="RP_B", granted_date="4/30/2026", expiry_date="4/29/2027", ecerpac_no="AB260500032-001"),
         ]),
    dict(position_index=13, full_name="Patil Vargish Vishnu", qualification="Dip. Biz Mgt", sex="MALE", dob="9/27/1988",
         nationality="Indian", passport_no="R7619319", ecerpac_no="AB260300974", permit_type="RP_A",
         granted_date="3/5/2026", expiry_date="3/4/2027", place_town="Lagos", biometric_no=None,
         dependants=[
             dict(full_name="Patil Amisha Vargish", relationship="spouse", passport_no="Y3922295", permit_type="RP_B", granted_date="3/12/2026", expiry_date="3/11/2027", ecerpac_no="AB260300974-002"),
             dict(full_name="Patil Rihan Vargish", relationship="minor", passport_no="CO947652", permit_type="RP_B", granted_date="3/12/2026", expiry_date="3/11/2027", ecerpac_no="AB260300974-001"),
         ]),
    dict(position_index=14, full_name="Saleem Jaffer Hassan", qualification="Computer Science", sex="MALE", dob="12/17/1983",
         nationality="Indian", passport_no="C3853019", ecerpac_no="AB260203421", permit_type="RP_A",
         granted_date="2/25/2026", expiry_date="2/24/2027", place_town="Lagos", biometric_no=None, dependants=[]),
]


SAMPLE_COMPANY_NAMES = [SAMPLE_COMPANY_NAME, "Altius Manufacturing Ltd"]


def _backfill_is_sample_flag(session):
    """Installs from before is_sample existed have the two sample companies
    stored with is_sample=False. Flip that on by name — idempotent, and
    scoped only to these two known sample company names."""
    session.query(Company).filter(
        Company.name.in_(SAMPLE_COMPANY_NAMES), Company.is_sample.is_(False)
    ).update({Company.is_sample: True}, synchronize_session=False)


def seed():
    run_migrations()

    with session_scope() as session:
        _backfill_is_sample_flag(session)
        if session.query(Company).filter(Company.name == SAMPLE_COMPANY_NAME).first():
            print("Sample data already present — skipping (this never overwrites real data).")
            _ensure_users(session)
            return

        geeta = Company(
            id=new_id(), name=SAMPLE_COMPANY_NAME, rc_number="RC-GEETA-0001",
            business_type="Plastic Manufacturing",
            full_address="Plot 9, Block E Badejo Kalesanwo Street Matori Industrial Estate, Mushin, Lagos.",
            itf_status="active", itf_expiry=d("12/31/2026"), nsitf_status="none",
            is_sample=True,
        )
        session.add(geeta)
        session.flush()

        positions = []
        for p in POSITION_SEEDS:
            pos = QuotaPosition(
                id=new_id(), company_id=geeta.id, role=p["role"], quota_ref=p["quota_ref"],
                effective_date=d(p["effective_date"]), expiry_date=d(p["expiry_date"]),
                is_pur=p.get("is_pur", False),
            )
            session.add(pos)
            session.flush()
            for name, qual in p["understudies"]:
                session.add(Understudy(id=new_id(), quota_position_id=pos.id, full_name=name, qualification=qual))
            positions.append(pos)

        expats_by_name = {}
        for e in EXPAT_SEEDS:
            expat = Expatriate(
                id=new_id(), company_id=geeta.id, quota_position_id=positions[e["position_index"]].id,
                full_name=e["full_name"], qualification=e["qualification"], sex=e["sex"], date_of_birth=d(e["dob"]),
                nationality=e["nationality"], passport_no=e["passport_no"], passport_expiry=d("12/31/2029"),
                ecerpac_no=e["ecerpac_no"], permit_type=e["permit_type"],
                cerpac_granted_date=d(e["granted_date"]), cerpac_expiry_date=d(e["expiry_date"]),
                place_town=e["place_town"], biometric_no=e["biometric_no"],
            )
            session.add(expat)
            session.flush()
            for dep in e["dependants"]:
                session.add(Dependant(
                    id=new_id(), expatriate_id=expat.id, full_name=dep["full_name"], relationship_=dep["relationship"],
                    passport_no=dep["passport_no"], permit_type=dep["permit_type"],
                    granted_date=d(dep["granted_date"]), expiry_date=d(dep["expiry_date"]), ecerpac_no=dep["ecerpac_no"],
                ))
            expats_by_name[e["full_name"]] = expat.id

        session.flush()

        # June 2026 monthly return — filed, reproduced from the officer's real pack.
        facts = dict(nigerian_senior_count=12, nigerian_middle_count=26, nigerian_junior_count=192,
                      signatory_name=None, signatory_position=None)
        pack = build_return_pack(session, geeta.id, "2026-06", facts)
        session.add(MonthlyReturn(
            id=new_id(), company_id=geeta.id, month="2026-06", status="filed",
            generated_at=dt.datetime(2026, 7, 2), filed_at=dt.datetime(2026, 7, 2),
            snapshot_json=pack, **facts,
        ))

        # A live July 2026 draft return-in-progress, to demo the delta-capture step.
        session.add(MonthlyReturn(
            id=new_id(), company_id=geeta.id, month="2026-07", status="draft",
            nigerian_senior_count=12, nigerian_middle_count=26, nigerian_junior_count=193,
        ))

        # Demo jobs on Geeta — a CERPAC Renewal in progress, and a Quota Renewal.
        nikam_id = expats_by_name["Nikam Rakesh Pitambar"]
        cerpac_job = Job(
            id=new_id(), job_type="cerpac_renewal", subject_type="expatriate", company_id=geeta.id,
            expatriate_id=nikam_id, portal_target="NIS", stage="portal_upload", submitted_at=dt.datetime.utcnow(),
        )
        session.add(cerpac_job)
        session.flush()
        done_docs = ["Passport Biodata", "CV", "Certificate", "EQ Approval", "Employment Letter",
                     "Acceptance Letter", "Immigration Responsibility Letter", "Board Resolution (MD positions)",
                     "Current CERPAC", "Passport Photograph"]
        for name in done_docs:
            session.add(DocItem(id=new_id(), job_id=cerpac_job.id, name=name, received=True))
        for name in ["Payment Receipt", "Biometrics", "Approval"]:
            session.add(DocItem(id=new_id(), job_id=cerpac_job.id, name=name, received=False))
        session.add(JobStageEvent(id=new_id(), job_id=cerpac_job.id, stage="document_collection"))
        session.add(JobStageEvent(id=new_id(), job_id=cerpac_job.id, stage="portal_upload"))

        qcm_position = positions[9]  # Quality Control Manager — vacant, un-utilized
        qr_job = Job(
            id=new_id(), job_type="quota_renewal", subject_type="quota_position", company_id=geeta.id,
            quota_position_id=qcm_position.id, portal_target="FMI", stage="document_collection",
        )
        session.add(qr_job)
        session.flush()
        qr_docs = [
            ("Application Letter", True, False, None),
            ("Business Permit", True, False, None),
            ("Tax Clearance", False, True, "Awaiting from client accountant"),
            ("Current Tax Clearance", False, True, None),
            ("Expatriate Quota Returns (last 3 months)", False, False, None),
            ("Training Programme", True, False, None),
            ("List of Nigerian Understudies", True, False, None),
            ("List of Nigerian Senior Staff", True, False, None),
            ("Current Audited Financial Statement", False, True, None),
            ("ITF Compliance Certificate", True, False, None),
            ("Copy of Quota Approval to be renewed", True, False, None),
        ]
        for name, received, waiting, remark in qr_docs:
            session.add(DocItem(id=new_id(), job_id=qr_job.id, name=name, received=received, waiting_on_client=waiting, remark=remark))
        session.add(JobStageEvent(id=new_id(), job_id=qr_job.id, stage="document_collection"))

        # -------------------------------------------------------------------
        # Company 2: Altius Manufacturing Ltd — demonstrates the quota->CERPAC
        # gate (§7) and an overstay-risk red cell.
        # -------------------------------------------------------------------
        altius = Company(
            id=new_id(), name="Altius Manufacturing Ltd", rc_number="RC-ALTIUS-0002",
            business_type="Industrial Equipment", full_address="14 Amuwo Odofin Industrial Layout, Lagos.",
            itf_status="expired", itf_expiry=d("3/1/2026"), nsitf_status="none",
            is_sample=True,
        )
        session.add(altius)
        session.flush()

        today = dt.date.today()

        def in_days(n):
            return today + dt.timedelta(days=n)

        altius_position = QuotaPosition(
            id=new_id(), company_id=altius.id, role="Production Manager", quota_ref="A24-1190",
            effective_date=d("11/1/2024"), expiry_date=in_days(120),
        )
        session.add(altius_position)
        session.flush()
        session.add(Understudy(id=new_id(), quota_position_id=altius_position.id, full_name="Chukwuemeka Obi", qualification="B.Eng"))

        goldcoin_expat = Expatriate(
            id=new_id(), company_id=altius.id, quota_position_id=altius_position.id, full_name="Kowalski Jan",
            qualification="M.Eng Industrial", sex="MALE", date_of_birth=d("3/4/1980"), nationality="Polish",
            passport_no="PL5566778", passport_expiry=d("6/1/2028"), ecerpac_no="AB260900011", permit_type="RP_A",
            cerpac_granted_date=in_days(-300), cerpac_expiry_date=in_days(10), place_town="Lagos",
        )
        session.add(goldcoin_expat)
        session.flush()

        gate_job = Job(
            id=new_id(), job_type="cerpac_renewal", subject_type="expatriate", company_id=altius.id,
            expatriate_id=goldcoin_expat.id, portal_target="NIS", stage="document_collection",
        )
        session.add(gate_job)
        session.flush()
        for name in [
            "Passport Biodata", "CV", "Certificate", "EQ Approval", "Employment Letter",
            "Acceptance Letter", "Immigration Responsibility Letter", "Board Resolution (MD positions)",
            "Current CERPAC", "Passport Photograph", "Payment Receipt", "Biometrics", "Approval",
        ]:
            session.add(DocItem(id=new_id(), job_id=gate_job.id, name=name, received=True))
        session.add(JobStageEvent(id=new_id(), job_id=gate_job.id, stage="document_collection"))

        overstay_expat = Expatriate(
            id=new_id(), company_id=altius.id, full_name="Petrov Ivan", qualification="HND Mechanical",
            sex="MALE", date_of_birth=d("7/19/1985"), nationality="Ukrainian", passport_no="UA9988776",
            passport_expiry=d("1/1/2027"), ecerpac_no="AB260900099", permit_type="RP_A",
            cerpac_granted_date=in_days(-400), cerpac_expiry_date=in_days(-15), place_town="Lagos",
        )
        session.add(overstay_expat)
        session.flush()

        red_job = Job(
            id=new_id(), job_type="cerpac_renewal", subject_type="expatriate", company_id=altius.id,
            expatriate_id=overstay_expat.id, portal_target="NIS", stage="document_collection",
            query_note="Client slow to return signed employment letter — escalated 2x.",
        )
        session.add(red_job)
        session.flush()
        red_docs = [
            ("Passport Biodata", True, False), ("CV", True, False), ("Certificate", False, True),
            ("EQ Approval", False, False), ("Employment Letter", False, True), ("Acceptance Letter", False, False),
            ("Immigration Responsibility Letter", False, False), ("Board Resolution (MD positions)", False, False),
            ("Current CERPAC", True, False), ("Passport Photograph", False, True),
            ("Payment Receipt", False, False), ("Biometrics", False, False), ("Approval", False, False),
        ]
        for name, received, waiting in red_docs:
            session.add(DocItem(id=new_id(), job_id=red_job.id, name=name, received=received, waiting_on_client=waiting))
        session.add(JobStageEvent(id=new_id(), job_id=red_job.id, stage="document_collection"))

        # A position vacated but not yet freed online (§11 — deliberately manual).
        session.add(QuotaPosition(
            id=new_id(), company_id=altius.id, role="Finance Controller", quota_ref="A23-0087",
            effective_date=d("2/1/2023"), expiry_date=in_days(500), status="vacated_not_freed",
        ))

        # ---------------------------------------------------------------------
        # Users — one per role. Client user is scoped to Geeta.
        # ---------------------------------------------------------------------
        _ensure_users(session, geeta_id=geeta.id)

    print("Seed complete.")
    print("Login: officer@rabbiconsult.com / principal@rabbiconsult.com / client@geetaplastic.com — password: password123")


def _ensure_users(session, geeta_id: str | None = None):
    """Create the three demo accounts only if they don't already exist —
    never overwrites an existing user's password."""
    wanted = [
        ("officer@rabbiconsult.com", "officer", "Rabbi (Officer)", None),
        ("principal@rabbiconsult.com", "principal", "Principal", None),
        ("client@geetaplastic.com", "client", "Geeta Plastic Contact", geeta_id),
    ]
    pw_hash = bcrypt.hashpw(b"password123", bcrypt.gensalt()).decode()
    for email, role, full_name, company_id in wanted:
        if session.query(User).filter(User.email == email).first():
            continue
        if role == "client" and company_id is None:
            company_id = (
                session.query(Company.id).filter(Company.name == SAMPLE_COMPANY_NAME).scalar()
            )
        session.add(User(id=new_id(), email=email, password_hash=pw_hash, role=role, full_name=full_name, company_id=company_id))


if __name__ == "__main__":
    seed()
