import re
from typing import List, Dict
import streamlit as st
from utils.storage import load_contacts, save_contacts, add_or_update, get_last_updated

EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")

def valid_email(s: str) -> bool:
    return bool(EMAIL_RE.fullmatch((s or "").strip()))

def get_domains(contacts: List[Dict]) -> List[str]:
    domains = set()
    for c in contacts:
        email = c.get("email","").strip()
        if "@" in email:
            domains.add(email.split("@",1)[1].lower())
    return sorted(domains)

st.set_page_config(page_title="Contacts Manager", page_icon="📬", layout="wide")

# Header with last updated timestamp
col_title, col_save = st.columns([3, 1])
with col_title:
    st.title("📬 Contacts Manager")
    last_updated = get_last_updated()
    if last_updated:
        st.caption(f"💾 Last saved: {last_updated}")
    else:
        st.caption("💾 No saves yet")

# Load contacts
if "contacts" not in st.session_state:
    st.session_state.contacts = load_contacts()

contacts = st.session_state.contacts

# Prominent save button in header
with col_save:
    st.write("")  # Spacing
    if st.button("💾 Save Changes", type="primary", use_container_width=True):
        save_contacts(contacts)
        st.session_state.contacts = load_contacts()  # Reload to refresh
        contacts = st.session_state.contacts
        st.toast("✅ Saved successfully!", icon="💾")
        st.rerun()  # Refresh to show updated timestamp

st.divider()

# Sidebar filters
with st.sidebar:
    st.header("Filters")
    col_only = st.checkbox("Show core only", value=False)
    q = st.text_input("Search (name/email)", "")
    domain_opts = ["(all)"] + get_domains(contacts)
    domain = st.selectbox("Domain", options=domain_opts, index=0)
    st.divider()
    st.caption("💡 This app is modular. Add new features by creating files in the `pages/` directory.")

# Main layout
left, right = st.columns([2,1])

with left:
    st.subheader("Add / Update Contact")
    name = st.text_input("Name (optional)", key="new_name")
    email = st.text_input("Email", key="new_email", placeholder="user@example.com")
    core = st.checkbox("Core", key="new_core", value=False)
    if st.button("Add / Update", type="primary"):
        if not valid_email(email):
            st.error("Enter a valid email.")
        else:
            st.session_state.contacts = add_or_update(contacts, name, email, core)
            contacts = st.session_state.contacts
            st.success("Added/Updated.")

with right:
    st.subheader("Print Contact List")
    st.caption("Outputs plain-text emails separated by ';' for quick copy/paste into Outlook.")
    # Build filtered list
    filtered = contacts
    if col_only:
        filtered = [c for c in filtered if c.get("core")]
    if q.strip():
        qq = q.lower().strip()
        filtered = [c for c in filtered if qq in (c.get("name","").lower()) or qq in c.get("email","").lower()]
    if domain != "(all)":
        filtered = [c for c in filtered if c.get("email","").lower().endswith("@"+domain.lower())]

    emails = "; ".join([c["email"] for c in filtered if c.get("email")])
    st.text_area("Emails", value=emails, height=140)

    st.caption(f"{len(filtered)} contact(s) in current selection.")

st.divider()
st.subheader("Current Contacts")
if not contacts:
    st.info("No contacts yet.")
else:
    for c in contacts:
        with st.expander(f'{c.get("name") or "(no name)"} — {c.get("email","")}', expanded=False):
            nm = st.text_input("Name", value=c.get("name",""), key=f"nm::{c['email']}")
            corev = st.checkbox("Core", value=bool(c.get("core")), key=f"core::{c['email']}")
            if st.button("Update", key=f"upd::{c['email']}"):
                add_or_update(contacts, nm, c["email"], corev)
                st.toast("Updated", icon="✏️")
