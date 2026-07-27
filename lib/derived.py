"""Derived status engine (§5). Nothing here is ever persisted — every status
the user sees is computed on read from stored dates and doc counts.
"""

import datetime as dt
from dataclasses import dataclass, field


def _days_between(today: dt.date, target: dt.date) -> int:
    return (target - today).days


def cerpac_urgency(expiry_date: dt.date | None, today: dt.date | None = None) -> str:
    """CERPAC-track urgency — 30-day action threshold (§5)."""
    today = today or dt.date.today()
    if not expiry_date:
        return "monitoring"
    days_left = _days_between(today, expiry_date)
    if days_left < 0:
        return "expired"
    if days_left <= 7:
        return "urgent"
    if days_left <= 14:
        return "immediate_prep"
    if days_left <= 21:
        return "renewal_soon"
    if days_left <= 30:
        return "upcoming"
    return "monitoring"


def quota_urgency(expiry_date: dt.date | None, is_pur: bool, today: dt.date | None = None) -> str:
    """Quota-track urgency — 6-month action threshold (§5). PUR positions have no clock."""
    today = today or dt.date.today()
    if is_pur:
        return "pur"
    if not expiry_date:
        return "upcoming"
    days_left = _days_between(today, expiry_date)
    if days_left < 0:
        return "expired"
    if days_left <= 30:
        return "reminder_30"
    if days_left <= 60:
        return "reminder_60"
    if days_left <= 90:
        return "reminder_90"
    if days_left <= 180:
        return "renewal_due"  # action_date = expiry - 6 months
    return "upcoming"


def is_cerpac_expiring(u: str) -> bool:
    return u != "monitoring"


def is_quota_expiring(u: str) -> bool:
    return u not in ("upcoming", "pur")


def readiness_pct(received: int, required: int) -> int:
    if required <= 0:
        return 100
    return round((received / required) * 100)


def readiness_level(pct: int) -> str:
    if pct >= 100:
        return "ready"
    if pct >= 90:
        return "almost_ready"
    if pct >= 60:
        return "in_progress"
    return "not_ready"


def triage_quadrant(ready_pct: int, expiring: bool) -> str:
    """The home-screen grid (§5): readiness x time. `not_ready_expiring` is the
    point of the whole app — escalate, overstay risk."""
    ready = ready_pct >= 100
    if ready and expiring:
        return "ready_due"
    if ready and not expiring:
        return "ready_not_due"
    if not ready and expiring:
        return "not_ready_expiring"
    return "not_ready_time_left"


@dataclass
class GateResult:
    blocked: bool
    message: str | None = None
    extra: dict = field(default_factory=dict)


def check_quota_gate(quota_expiry_date: dt.date | None, is_pur: bool, today: dt.date | None = None) -> GateResult:
    """§7 — the gate that would have caught the Altius/Goldcoin cascade."""
    today = today or dt.date.today()
    if is_pur or not quota_expiry_date:
        return GateResult(blocked=False)
    days_left = _days_between(today, quota_expiry_date)
    six_months_days = 182
    if days_left < six_months_days:
        if days_left < 0:
            message = f"Quota position expired {abs(days_left)} days ago — renew quota before CERPAC. This will fail at NIS."
        else:
            message = f"Quota position expires in {days_left} days — renew quota before CERPAC. This will fail at NIS."
        return GateResult(blocked=True, message=message, extra={"days_until_quota_expiry": days_left})
    return GateResult(blocked=False, extra={"days_until_quota_expiry": days_left})


def check_itf_gate(itf_status: str, itf_active: bool) -> GateResult:
    """§8 — ITF gate is ACTIVE; NSITF is wired but off (checked identically once flipped)."""
    if not itf_active:
        return GateResult(blocked=False)
    if itf_status != "active":
        return GateResult(blocked=True, message="ITF compliance certificate is not active — cannot submit this job.")
    return GateResult(blocked=False)


def check_nsitf_gate(nsitf_status: str, nsitf_active: bool) -> GateResult:
    if not nsitf_active:
        return GateResult(blocked=False)
    if nsitf_status != "active":
        return GateResult(blocked=True, message="NSITF compliance certificate is not active — cannot submit this job.")
    return GateResult(blocked=False)
