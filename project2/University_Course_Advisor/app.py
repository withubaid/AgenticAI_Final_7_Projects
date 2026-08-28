import streamlit as st

from agent import run_agent


st.set_page_config(
    page_title="Knowledge-Based Decision Agent",
    page_icon="🧠"
)

st.title("🧠 Knowledge-Based Decision Agent")

question = st.text_area(
    "Enter your question",
    placeholder="Example: What is LangGraph?"
)

if st.button("Search Knowledge"):
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Retrieving knowledge..."):
            try:
                answer = run_agent(question)

                st.success("Answer")
                st.write(answer)

            except Exception as e:
                st.error(f"Error: {e}")