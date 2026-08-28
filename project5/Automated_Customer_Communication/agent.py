import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.tools import StructuredTool
from langgraph.prebuilt import create_react_agent

from tools import (
    get_current_date,
    validate_email,
    prepare_notification
)


load_dotenv()

llm = ChatOpenAI(
    model="google/gemini-2.5-flash",
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
    temperature=0
)


tools = [
    StructuredTool.from_function(
        func=get_current_date,
        name="get_current_date",
        description="Get the current date."
    ),
    StructuredTool.from_function(
        func=validate_email,
        name="validate_email",
        description="Validate an email address."
    ),
    StructuredTool.from_function(
        func=prepare_notification,
        name="prepare_notification",
        description="Prepare a notification for a recipient."
    )
]


agent = create_react_agent(
    model=llm,
    tools=tools
)


def run_agent(request: str):

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": request
                }
            ]
        }
    )

    return result["messages"][-1].content