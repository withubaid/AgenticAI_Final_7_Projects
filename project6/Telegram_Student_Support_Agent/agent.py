import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.tools import StructuredTool
from langgraph.prebuilt import create_react_agent

from tools import get_date, calculate, text_summary


load_dotenv()

llm = ChatOpenAI(
    model="google/gemini-2.5-flash",
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
    temperature=0
)


tools = [
    StructuredTool.from_function(
        func=get_date,
        name="get_date",
        description="Get today's date."
    ),
    StructuredTool.from_function(
        func=calculate,
        name="calculate",
        description="Calculate a mathematical expression."
    ),
    StructuredTool.from_function(
        func=text_summary,
        name="text_summary",
        description="Count words and characters in text."
    )
]


agent = create_react_agent(
    model=llm,
    tools=tools
)


def run_agent(message: str):

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": message
                }
            ]
        }
    )

    return result["messages"][-1].content