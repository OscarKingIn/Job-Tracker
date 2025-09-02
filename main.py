from __future__ import annotations
import streamlit as st
from datetime import date
from app.tracker import (
    ensure_db, add_application, get_all, set_status, remove,
    get_one, status_counts, STATUSES
)
from app.ai_helper import suggest_next_steps, draft_followup_email

st.set_page_config(page_title="SMART JOB APPLICATION TRACKER", layout="wide")
st.title("💼 SMART JOB APPLICATION TRACKER")
st.caption("TRACK APPLICATIONS, MANAGE STATUSES, AND GET AI-POWERED GUIDANCE.")

# Initialize DB
ensure_db()

# --- Sidebar: Add new application ---
with st.sidebar:
    st.header("➕ Add Application")
    with st.form("add_app_form", clear_on_submit=True):
        company = st.text_input("Company", max_chars=120)
        role = st.text_input("Role / Title", max_chars=120)
        status = st.selectbox("Status", STATUSES, index=0)
        colA, colB = st.columns(2)
        with colA:
            applied_date = st.date_input("Applied Date", value=date.today())
        with colB:
            deadline = st.date_input("Deadline", value=None, min_value=date.today()) if st.checkbox("Has deadline?") else None
        location = st.text_input("Location (optional)", max_chars=120)
        link = st.text_input("Job Link (optional)", max_chars=300)
        salary = st.text_input("Salary (optional)", max_chars=80)
        notes = st.text_area("Notes", height=100)

        submitted = st.form_submit_button("Add")
        if submitted:
            if not company or not role:
                st.error("Company and Role are required.")
            else:
                payload = {
                    "company": company.strip(),
                    "role": role.strip(),
                    "status": status,
                    "applied_date": str(applied_date) if applied_date else "",
                    "deadline": str(deadline) if deadline else "",
                    "location": location.strip(),
                    "link": link.strip(),
                    "salary": salary.strip(),
                    "notes": notes.strip(),
                }
                app_id = add_application(payload)
                st.success(f"Added application #{app_id} — {company} · {role}")

# --- Filters ---
st.subheader("Your Applications")
f_col1, f_col2, f_col3 = st.columns([2,2,1])
with f_col1:
    search = st.text_input("Search (company, role, notes)")
with f_col2:
    filter_statuses = st.multiselect("Filter by status", STATUSES, default=[])
with f_col3:
    order = st.selectbox("Order by", ["updated_at DESC", "created_at DESC", "company ASC", "role ASC"])

# --- List & metrics ---
apps = get_all(search=search, filter_statuses=filter_statuses)
counts = status_counts(apps)
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total", counts.get("Total", 0))
m2.metric("Applied", counts.get("Applied", 0))
m3.metric("Interview", counts.get("Interview", 0))
m4.metric("Offer", counts.get("Offer", 0))

# Display table
if apps:
    st.dataframe(
        [{k: v for k, v in a.items() if k not in ("notes",)} for a in apps],
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No applications yet. Add one from the sidebar.")

# --- Manage a specific application ---
if apps:
    st.markdown("---")
    st.subheader("Manage Application")

    # Build a nice label like "123 — Company · Role (Status)"
    options = {a["id"]: f"{a['id']} — {a['company']} · {a['role']} ({a['status']})" for a in apps}
    app_id = st.selectbox("Pick an application", options=list(options.keys()), format_func=lambda i: options[i])

    selected = get_one(int(app_id))
    if selected:
        c1, c2 = st.columns(2)
        with c1:
            st.write("**Details**")
            st.write(f"**Company:** {selected.get('company')}")
            st.write(f"**Role:** {selected.get('role')}")
            st.write(f"**Status:** {selected.get('status')}")
            st.write(f"**Applied:** {selected.get('applied_date') or '—'}  |  **Deadline:** {selected.get('deadline') or '—'}")
            st.write(f"**Location:** {selected.get('location') or '—'}")
            st.write(f"**Link:** {selected.get('link') or '—'}")
            st.write(f"**Salary:** {selected.get('salary') or '—'}")
            if selected.get("notes"):
                with st.expander("Notes"):
                    st.write(selected["notes"])

        with c2:
            st.write("**Update Status**")
            new_status = st.selectbox("New status", STATUSES, index=STATUSES.index(selected.get("status","Wishlist")))
            ucol1, ucol2 = st.columns(2)
            with ucol1:
                if st.button("Save Status"):
                    set_status(int(app_id), new_status)
                    st.success("Status updated. Refresh the selection to see changes.")
            with ucol2:
                if st.button("Delete Application", type="primary"):
                    remove(int(app_id))
                    st.success("Application deleted. Refresh the page to update the list.")

        st.markdown("---")
        st.subheader("🤖 AI Assistant")
        aicol1, aicol2 = st.columns(2)
        with aicol1:
            if st.button("Suggest Next Steps"):
                suggestion = suggest_next_steps(selected)
                st.write(suggestion)
        with aicol2:
            if st.button("Draft Follow-up Email"):
                email = draft_followup_email(selected)
                st.code(email, language="markdown")
