"""SQLAlchemy models mirroring the data model (§3 of the build brief).

Status fields are plain strings (validated in Python, see lib/job_types.py
and lib/derived.py) rather than DB enums — keeps the schema simple to
evolve for a small non-technical-maintained tool. Dates are real DATE /
TIMESTAMP columns; nothing computed is ever stored as a column — urgency,
readiness, and gate results are always derived on read (lib/derived.py).
"""

import datetime as dt

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from lib.db import new_id


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    role: Mapped[str] = mapped_column(String, nullable=False)  # officer | principal | client
    full_name: Mapped[str] = mapped_column(String, nullable=False)
    company_id: Mapped[str | None] = mapped_column(ForeignKey("companies.id"), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())


class Company(Base):
    __tablename__ = "companies"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String, nullable=False)
    rc_number: Mapped[str | None] = mapped_column(String)
    business_type: Mapped[str | None] = mapped_column(String)
    full_address: Mapped[str | None] = mapped_column(Text)

    # Synthetic sales-demo company (Geeta/Altius) — never real client data.
    # Toggle-hide or clear from Companies; never touched by real data entry.
    is_sample: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")

    itf_status: Mapped[str] = mapped_column(String, default="none")  # active | expired | none
    itf_expiry: Mapped[dt.date | None] = mapped_column(Date)
    nsitf_status: Mapped[str] = mapped_column(String, default="none")
    nsitf_expiry: Mapped[dt.date | None] = mapped_column(Date)

    created_at: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    quota_positions: Mapped[list["QuotaPosition"]] = relationship(back_populates="company", cascade="all, delete-orphan")
    expatriates: Mapped[list["Expatriate"]] = relationship(back_populates="company", cascade="all, delete-orphan")
    jobs: Mapped[list["Job"]] = relationship(back_populates="company", cascade="all, delete-orphan")
    monthly_returns: Mapped[list["MonthlyReturn"]] = relationship(back_populates="company", cascade="all, delete-orphan")


class QuotaPosition(Base):
    __tablename__ = "quota_positions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id"), nullable=False)
    role: Mapped[str] = mapped_column(String, nullable=False)
    quota_ref: Mapped[str | None] = mapped_column(String)
    effective_date: Mapped[dt.date | None] = mapped_column(Date)
    expiry_date: Mapped[dt.date | None] = mapped_column(Date)
    is_pur: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[str] = mapped_column(String, default="active")  # active | vacated_not_freed | freed

    created_at: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    company: Mapped["Company"] = relationship(back_populates="quota_positions")
    expatriates: Mapped[list["Expatriate"]] = relationship(back_populates="quota_position")
    understudies: Mapped[list["Understudy"]] = relationship(back_populates="quota_position", cascade="all, delete-orphan")
    jobs: Mapped[list["Job"]] = relationship(back_populates="quota_position")


class Understudy(Base):
    __tablename__ = "understudies"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    quota_position_id: Mapped[str] = mapped_column(ForeignKey("quota_positions.id"), nullable=False)
    full_name: Mapped[str] = mapped_column(String, nullable=False)
    qualification: Mapped[str | None] = mapped_column(String)

    quota_position: Mapped["QuotaPosition"] = relationship(back_populates="understudies")


class Expatriate(Base):
    __tablename__ = "expatriates"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id"), nullable=False)
    quota_position_id: Mapped[str | None] = mapped_column(ForeignKey("quota_positions.id"))

    surname_initial: Mapped[str | None] = mapped_column(String)
    full_name: Mapped[str] = mapped_column(String, nullable=False)
    qualification: Mapped[str | None] = mapped_column(String)
    sex: Mapped[str | None] = mapped_column(String)
    date_of_birth: Mapped[dt.date | None] = mapped_column(Date)
    nationality: Mapped[str | None] = mapped_column(String)
    passport_no: Mapped[str | None] = mapped_column(String)
    passport_expiry: Mapped[dt.date | None] = mapped_column(Date)
    ecerpac_no: Mapped[str | None] = mapped_column(String)
    aliens_reg_no: Mapped[str | None] = mapped_column(String)
    biometric_no: Mapped[str | None] = mapped_column(String)
    permit_type: Mapped[str | None] = mapped_column(String)  # RP_A | RP_B | TWP | VISITOR
    cerpac_granted_date: Mapped[dt.date | None] = mapped_column(Date)
    cerpac_expiry_date: Mapped[dt.date | None] = mapped_column(Date)
    place_town: Mapped[str | None] = mapped_column(String)
    status: Mapped[str] = mapped_column(String, default="active")  # active | awaiting | deleted

    created_at: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    company: Mapped["Company"] = relationship(back_populates="expatriates")
    quota_position: Mapped["QuotaPosition | None"] = relationship(back_populates="expatriates")
    dependants: Mapped[list["Dependant"]] = relationship(back_populates="expatriate", cascade="all, delete-orphan")
    jobs: Mapped[list["Job"]] = relationship(back_populates="expatriate")


class Dependant(Base):
    __tablename__ = "dependants"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    expatriate_id: Mapped[str] = mapped_column(ForeignKey("expatriates.id"), nullable=False)

    full_name: Mapped[str] = mapped_column(String, nullable=False)
    relationship_: Mapped[str] = mapped_column("relationship", String, nullable=False)
    passport_no: Mapped[str | None] = mapped_column(String)
    passport_expiry: Mapped[dt.date | None] = mapped_column(Date)
    ecerpac_no: Mapped[str | None] = mapped_column(String)
    permit_type: Mapped[str | None] = mapped_column(String)
    granted_date: Mapped[dt.date | None] = mapped_column(Date)
    expiry_date: Mapped[dt.date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String, default="active")

    created_at: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    expatriate: Mapped["Expatriate"] = relationship(back_populates="dependants")


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    subject_type: Mapped[str] = mapped_column(String, nullable=False)  # company | quota_position | expatriate
    quota_position_id: Mapped[str | None] = mapped_column(ForeignKey("quota_positions.id"))
    expatriate_id: Mapped[str | None] = mapped_column(ForeignKey("expatriates.id"))
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id"), nullable=False)

    job_type: Mapped[str] = mapped_column(String, nullable=False)
    stage: Mapped[str] = mapped_column(String, default="document_collection")
    query_note: Mapped[str | None] = mapped_column(Text)
    rejection_note: Mapped[str | None] = mapped_column(Text)
    portal_target: Mapped[str | None] = mapped_column(String)
    fast_track: Mapped[bool] = mapped_column(Boolean, default=False)

    started_at: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())
    submitted_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    approved_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    collected_at: Mapped[dt.datetime | None] = mapped_column(DateTime)

    created_at: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    company: Mapped["Company"] = relationship(back_populates="jobs")
    quota_position: Mapped["QuotaPosition | None"] = relationship(back_populates="jobs")
    expatriate: Mapped["Expatriate | None"] = relationship(back_populates="jobs")
    doc_items: Mapped[list["DocItem"]] = relationship(back_populates="job", cascade="all, delete-orphan")
    stage_events: Mapped[list["JobStageEvent"]] = relationship(back_populates="job", cascade="all, delete-orphan")


class JobStageEvent(Base):
    __tablename__ = "job_stage_events"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    job_id: Mapped[str] = mapped_column(ForeignKey("jobs.id"), nullable=False)
    stage: Mapped[str] = mapped_column(String, nullable=False)
    note: Mapped[str | None] = mapped_column(Text)
    entered_at: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())

    job: Mapped["Job"] = relationship(back_populates="stage_events")


class DocItem(Base):
    __tablename__ = "doc_items"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    job_id: Mapped[str] = mapped_column(ForeignKey("jobs.id"), nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    received: Mapped[bool] = mapped_column(Boolean, default=False)
    remark: Mapped[str | None] = mapped_column(Text)
    waiting_on_client: Mapped[bool] = mapped_column(Boolean, default=False)

    job: Mapped["Job"] = relationship(back_populates="doc_items")


class MonthlyReturn(Base):
    __tablename__ = "monthly_returns"
    __table_args__ = (UniqueConstraint("company_id", "month", name="uq_monthly_return_company_month"),)

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id"), nullable=False)
    month: Mapped[str] = mapped_column(String, nullable=False)  # YYYY-MM
    status: Mapped[str] = mapped_column(String, default="draft")  # draft | filed
    generated_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    filed_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    snapshot_json: Mapped[dict | None] = mapped_column(JSON)

    nigerian_senior_count: Mapped[int] = mapped_column(Integer, default=0)
    nigerian_middle_count: Mapped[int] = mapped_column(Integer, default=0)
    nigerian_junior_count: Mapped[int] = mapped_column(Integer, default=0)
    signatory_name: Mapped[str | None] = mapped_column(String)
    signatory_position: Mapped[str | None] = mapped_column(String)

    created_at: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    company: Mapped["Company"] = relationship(back_populates="monthly_returns")
