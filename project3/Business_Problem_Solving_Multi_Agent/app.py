import streamlit as st

from graph import run_multi_agent


st.set_page_config(
    page_title="Multi-Agent Problem Solving",
    page_icon="🤖"
)

st.title("🤖 Multi-Agent Problem Solving System")

task = st.text_area(
    "Enter your problem",
    placeholder="Example: Create a plan for learning Python in 30 days."
)

if st.button("Solve Problem"):

    if not task.strip():
        st.warning("Please enter a problem.")

    else:
        with st.spinner("Agents are collaborating..."):

            try:
                result = run_multi_agent(task)

                st.subheader("Agent Workflow")

                with st.expander("Planner Agent"):
                    st.write(result["plan"])

                with st.expander("Research Agent"):
                    st.write(result["research"])

                with st.expander("Solver Agent"):
                    st.write(result["solution"])

                with st.expander("Reviewer Agent"):
                    st.write(result["final_answer"])

                st.success("Task completed.")

            except Exception as e:
                st.error(f"Error: {e}")