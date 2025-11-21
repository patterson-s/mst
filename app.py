import streamlit as st

st.set_page_config(page_title="CommsHub", page_icon="🗂️", layout="wide")
st.title("CommsHub")
st.caption("Modular ops tools for a research group. Add/remove features via the `pages/` directory.")

st.markdown(
    "- Contacts: manage mailing list; add contacts; print semicolon-separated email lists for Outlook.\n"
    "- Calendar: (placeholder) add a page under `pages/` when ready.\n"
    "- Comms Planner: (placeholder) add a page under `pages/` when ready."
)

st.info("Use the left sidebar to navigate modules. This app is modular: delete or add pages as needed.")
