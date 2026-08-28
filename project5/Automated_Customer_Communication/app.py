import streamlit as st

from agent import run_agent


st.set_page_config(
    page_title="Intelligent Communication Assistant",
    page_icon="📨"
)

st.title("📨 Intelligent Communication Assistant")

request = st.text_area(
    "Enter your communication request",
    placeholder=(
        "Example: Prepare a notification for Ali "
        "saying that the meeting is tomorrow."
    )
)

if st.button("Process Communication"):

    if not request.strip():
        st.warning("Please enter a request.")

    else:

        with st.spinner("Processing communication..."):

            try:
                result = run_agent(request)

                st.success("Communication processed")
                st.write(result)

            except Exception as e:
                st.error(f"Error: {e}")