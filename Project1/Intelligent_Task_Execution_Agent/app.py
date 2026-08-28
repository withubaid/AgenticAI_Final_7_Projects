import streamlit as st

from agent import run_agent


st.set_page_config(
    page_title="Intelligent Task Execution Agent",
    page_icon="🤖"
)

st.title("🤖 Intelligent Task Execution Agent")

st.write("Enter a goal and the agent will decide which tool to use.")

goal = st.text_area(
    "Enter your goal",
    placeholder="Example: Calculate 25 * 8"
)

if st.button("Execute Task"):
    if not goal.strip():
        st.warning("Please enter a goal.")
    else:
        with st.spinner("Agent is working..."):
            try:
                result = run_agent(goal)
                st.success("Task completed")
                st.write(result)

            except Exception as e:
                st.error(f"Error: {e}")