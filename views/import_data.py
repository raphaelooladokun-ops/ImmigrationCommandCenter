import pandas as pd
import streamlit as st

from lib.chrome import sidebar_chrome
from lib.csv_templates import TEMPLATES, build_template_csv
from lib.db import session_scope
from lib.importer import PREVIEWERS, commit_rows, read_csv
from lib.legacy_import import (
    preview_quota_information, commit_quota_information,
    preview_visa_cerpac, commit_visa_cerpac,
)
from lib.models import Company
from lib.theme import inject_css

ENTITY_LABELS = {
    "companies": "Companies",
    "quota_positions": "Quota Positions",
    "expatriates": "Expatriates",
    "dependants": "Dependants",
    "understudies": "Understudies",
}
IMPORT_ORDER = ["companies", "quota_positions", "expatriates", "dependants", "understudies"]


def _render_templates():
    st.markdown("#### Download clean templates")
    st.caption("Fill these in — one row per record — rather than trying to reuse the existing broken spreadsheets. Import in this order: Companies → Quota Positions → Expatriates → Dependants / Understudies.")
    cols = st.columns(len(IMPORT_ORDER))
    for col, entity in zip(cols, IMPORT_ORDER):
        with col:
            st.download_button(
                ENTITY_LABELS[entity], data=build_template_csv(entity),
                file_name=f"{entity}_template.csv", mime="text/csv", use_container_width=True,
            )
    with st.expander("Column notes"):
        for entity in IMPORT_ORDER:
            spec = TEMPLATES[entity]
            st.markdown(f"**{ENTITY_LABELS[entity]}**: `{', '.join(spec['columns'])}`")
            if spec["notes"]:
                st.caption(spec["notes"])


def _render_clean_importer():
    st.markdown("#### Import a filled-in template")
    entity = st.selectbox("What are you importing?", IMPORT_ORDER, format_func=lambda e: ENTITY_LABELS[e])
    uploaded = st.file_uploader(f"Upload {ENTITY_LABELS[entity]} CSV", type="csv", key=f"upload_{entity}")
    if not uploaded:
        return

    with session_scope() as session:
        try:
            df = read_csv(uploaded)
        except Exception as e:
            st.error(f"Could not read this file as CSV: {e}")
            return

        expected_cols = set(TEMPLATES[entity]["columns"])
        missing = expected_cols - set(df.columns)
        if missing:
            st.error(f"This file is missing required columns: {', '.join(sorted(missing))}. Download the template above and check your headers.")
            return

        rows = PREVIEWERS[entity](df, session)
        to_create = [r for r in rows if r.action == "create"]
        to_skip = [r for r in rows if r.action == "skip"]
        to_error = [r for r in rows if r.action == "error"]

        st.markdown("##### Preview")
        c1, c2, c3 = st.columns(3)
        c1.metric("Will create", len(to_create))
        c2.metric("Will skip (already exist)", len(to_skip))
        c3.metric("Errors — will not import", len(to_error))

        if to_error:
            st.markdown("**Rows with errors:**")
            st.dataframe(pd.DataFrame([{"Row": r.row_number, "Summary": r.summary, "Errors": "; ".join(r.errors)} for r in to_error]), use_container_width=True, hide_index=True)

        if to_create:
            st.markdown("**Will be created:**")
            st.dataframe(pd.DataFrame([{"Row": r.row_number, "Record": r.summary} for r in to_create]), use_container_width=True, hide_index=True)

        if not to_create:
            st.info("Nothing to import.")
            return

        confirm = st.checkbox(f"I've reviewed the preview — create these {len(to_create)} record(s).", key=f"confirm_{entity}")
        if st.button("Confirm import", type="primary", disabled=not confirm):
            created = commit_rows(session, to_create)
            st.success(f"Imported {created} {ENTITY_LABELS[entity].lower()}.")


def _render_legacy_importer():
    st.markdown("#### Best-effort import from your monthly-returns format")
    st.caption(
        "Upload the Quota Information sheet and/or the Visa/CERPAC Information sheet exactly as exported. "
        "This is heuristic — rows it can't confidently parse are listed, not guessed at, and nothing is written until you confirm."
    )
    with session_scope() as session:
        companies = session.query(Company).order_by(Company.name).all()
        if not companies:
            st.info("Create a company first (Companies page) before importing its positions/expatriates.")
            return
        company = st.selectbox("Which company is this for?", companies, format_func=lambda c: c.name)

        tab1, tab2 = st.tabs(["Quota Information sheet", "Visa/CERPAC Information sheet"])

        with tab1:
            f = st.file_uploader("Upload Quota Information CSV", type="csv", key="legacy_quota_upload")
            if f:
                text = f.getvalue().decode("utf-8", errors="replace")
                preview = preview_quota_information(text)
                st.metric("Quota positions parsed", len(preview.quota_positions))
                if preview.quota_positions:
                    st.dataframe(pd.DataFrame([{
                        "Role": p["role"], "Quota ref": p["quota_ref"], "Effective": p["effective_date"],
                        "Expiry": "PUR" if p["is_pur"] else p["expiry_date"],
                        "Filling": p["filling_expatriate_name"] or "vacant",
                        "Understudies": ", ".join(u["full_name"] for u in p["understudies"]) or "—",
                    } for p in preview.quota_positions]), use_container_width=True, hide_index=True)
                if preview.unparsed:
                    st.markdown("**Could not parse:**")
                    for msg in preview.unparsed:
                        st.warning(msg)
                if preview.quota_positions:
                    confirm = st.checkbox(f"Create these {len(preview.quota_positions)} quota position(s) for {company.name}.", key="confirm_legacy_quota")
                    if st.button("Confirm import", type="primary", key="commit_legacy_quota", disabled=not confirm):
                        created = commit_quota_information(session, company.id, preview.quota_positions)
                        st.success(f"Imported {created} quota position(s).")

        with tab2:
            f2 = st.file_uploader("Upload Visa/CERPAC Information CSV", type="csv", key="legacy_visa_upload")
            if f2:
                text2 = f2.getvalue().decode("utf-8", errors="replace")
                preview2 = preview_visa_cerpac(text2)
                dep_count = sum(len(e["dependants"]) for e in preview2.expatriates)
                c1, c2 = st.columns(2)
                c1.metric("Expatriates parsed", len(preview2.expatriates))
                c2.metric("Dependants parsed", dep_count)
                if preview2.expatriates:
                    st.dataframe(pd.DataFrame([{
                        "Name": e["full_name"], "Position": e["position"], "Nationality": e["nationality"],
                        "Passport": e["passport_no"], "e-CERPAC": e["ecerpac_no"], "Dependants": len(e["dependants"]),
                    } for e in preview2.expatriates]), use_container_width=True, hide_index=True)
                if preview2.unparsed:
                    st.markdown("**Could not parse:**")
                    for msg in preview2.unparsed:
                        st.warning(msg)
                if preview2.expatriates:
                    confirm2 = st.checkbox(f"Create these {len(preview2.expatriates)} expatriate(s) and {dep_count} dependant(s) for {company.name}.", key="confirm_legacy_visa")
                    if st.button("Confirm import", type="primary", key="commit_legacy_visa", disabled=not confirm2):
                        created = commit_visa_cerpac(session, company.id, preview2.expatriates)
                        st.success(f"Imported {created} expatriate(s).")


def render():
    inject_css()
    sidebar_chrome()
    st.markdown('<h1 class="icc-title" style="font-size:1.7rem;">Import Data</h1>', unsafe_allow_html=True)

    _render_templates()
    st.divider()
    _render_clean_importer()
    st.divider()
    _render_legacy_importer()
