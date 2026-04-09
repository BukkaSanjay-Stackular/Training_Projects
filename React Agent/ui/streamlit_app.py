import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


import streamlit as st
from app.agent import run_agent
from app.utils import format_agent_output

st.set_page_config(
    page_title="AI Job Search Agent",
    page_icon="💼",
    layout="wide" 
)

st.title("💼 AI Job Search Agent")
st.write(
    """
Search for **AI/ML internships or fresher jobs**
across **LinkedIn listings** in:

- Hyderabad
- Bangalore
- Chennai
"""
)
query=st.text_input(
    "Enter Job Search Query",
    "AIML internship or freshers job in Hyderabad Bangalore Chennai"
)

if st.button("🔍 Search Jobs"):
    with st.spinner("Searching for lates job openings..."):
        result=run_agent(query)
        output=format_agent_output(result)

    st.success("Results Found")
    st.markdown(output)