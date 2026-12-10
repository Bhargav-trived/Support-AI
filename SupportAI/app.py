import streamlit as st

from engine import SupportAI

st.set_page_config(page_title="SupportAI", page_icon="🛠️")
st.title("🛠️ SupportAI")
st.caption("Incident triage and resolution assistant")


@st.cache_resource
def load():
    return SupportAI()


ticket = st.text_area("Describe the incident", placeholder="SFTP channel is failing with a timeout")
if st.button("Analyze", type="primary") and ticket.strip():
    r = load().answer(ticket)
    a, b = st.columns(2)
    a.metric("Category", r["category"])
    b.metric("Priority", r["priority"])
    st.subheader("Recommendation")
    st.write(r["reply"])
    if r["hits"]:
        st.subheader("Similar incidents")
        st.dataframe([{k: h[k] for k in ("id", "issue", "score")} for h in r["hits"]], hide_index=True)
