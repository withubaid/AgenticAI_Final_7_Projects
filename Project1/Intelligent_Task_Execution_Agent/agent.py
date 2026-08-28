import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.tools import StructuredTool
from langgraph.prebuilt import create_react_agent

from tools import calculate, get_current_date, text_analyzer

load_dotenv()

llm = ChatOpenAI(
    model="google/gemini-2.5-flash",
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
    temperature=0
)

tools = [
    StructuredTool.from_function(
        func=calculate,
        name="calculate",
        description="Calculate a mathematical expression."
    ),
    StructuredTool.from_function(
        func=get_current_date,
        name="get_current_date",
        description="Get the current date."
    ),
    StructuredTool.from_function(
        func=text_analyzer,
        name="text_analyzer",
        description="Analyze text and return word and character count."
    ),
]

agent = create_react_agent(
    model=llm,
    tools=tools
)


def run_agent(user_goal: str) -> str:
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": user_goal
                }
            ]
        }
    )

    return result["messages"][-1].content