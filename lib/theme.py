import streamlit as st

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@600;700;800&family=Lato:wght@400;700&display=swap');

:root {
  --navy: #0A2540;
  --navy-tint: #6b7c93;
  --teal: #1ABC9C;
  --red: #E24B4A;
  --coral: #EF9F27;
  --amber: #F5C518;
  --border: #e1e6ec;
}

h1, h2, h3, .icc-title { font-family: 'Montserrat', sans-serif !important; color: var(--navy); }
body, p, div, span, label { font-family: 'Lato', sans-serif; }

.icc-pill {
  display: inline-flex; align-items: center; gap: 0.3rem;
  padding: 0.18rem 0.7rem; border-radius: 999px;
  font-size: 0.78rem; font-weight: 700; color: white; white-space: nowrap;
}
.icc-expired, .icc-urgent { background: var(--red); }
.icc-renewal_due, .icc-immediate_prep, .icc-reminder_30 { background: var(--coral); }
.icc-renewal_soon, .icc-reminder_60, .icc-in_progress { background: var(--amber); color: var(--navy); }
.icc-upcoming, .icc-reminder_90, .icc-almost_ready, .icc-monitoring { background: #dce3ea; color: var(--navy); }
.icc-ready, .icc-active { background: var(--teal); }
.icc-pur, .icc-neutral { background: var(--navy-tint); }
.icc-not_ready { background: var(--red); }

.icc-card {
  background: white; border: 1px solid var(--border); border-radius: 12px;
  padding: 0.9rem 1.1rem; margin-bottom: 0.6rem;
}
.icc-redcell-badge {
  background: var(--red); color: white; font-weight: 700; padding: 0.3rem 0.8rem;
  border-radius: 999px; display: inline-block;
}
</style>
"""

URGENCY_LABELS = {
    "expired": "Expired", "urgent": "Urgent", "immediate_prep": "Immediate prep",
    "renewal_soon": "Renewal soon", "upcoming": "Upcoming", "monitoring": "Monitoring",
    "pur": "PUR", "renewal_due": "Renewal due", "reminder_90": "90-day reminder",
    "reminder_60": "60-day reminder", "reminder_30": "30-day reminder",
}
READINESS_LABELS = {"ready": "Ready", "almost_ready": "Almost ready", "in_progress": "In progress", "not_ready": "Not ready"}
STAGE_LABELS = {
    "document_collection": "Document collection", "portal_upload": "Portal upload", "payment": "Payment",
    "biometrics": "Biometrics", "ministry_review": "Ministry review", "query": "Query", "approval": "Approval",
}
QUADRANT_LABELS = {
    "ready_due": "Ready — submit now", "ready_not_due": "Ready — not due yet",
    "not_ready_expiring": "Not ready & expiring — escalate", "not_ready_time_left": "Not ready — time left",
}


def inject_css():
    st.markdown(_CSS, unsafe_allow_html=True)


def pill_html(value: str, label: str | None = None) -> str:
    label = label or URGENCY_LABELS.get(value, value)
    return f'<span class="icc-pill icc-{value}">{label}</span>'


def fmt_date(value) -> str:
    if not value:
        return "—"
    if isinstance(value, str):
        import datetime as dt
        value = dt.date.fromisoformat(value)
    return value.strftime("%d %b %Y")
