import streamlit as st

from agent import run_agent


st.set_page_config(
    page_title="Telegram Agentic AI Assistant",
    page_icon="🤖"
)

st.title("🤖 Telegram Agentic AI Assistant")

st.info(
    "This interface tests the same Agentic AI system "
    "used by the Telegram bot."
)

message = st.text_area(
    "Enter a Telegram-style message",
    placeholder="Example: Calculate 25 * 40"
)

if st.button("Send to Agent"):

    if not message.strip():

        st.warning("Please enter a message.")

    else:

        with st.spinner("Agent is processing..."):

            try:

                answer = run_agent(message)

                st.subheader("Agent Response")
                st.write(answer)

            except Exception as e:

                st.error(f"Error: {e}")