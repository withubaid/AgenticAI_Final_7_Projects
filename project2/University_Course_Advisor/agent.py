import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from typing_extensions import TypedDict

from rag import get_retriever


load_dotenv()

llm = ChatOpenAI(
    model="google/gemini-2.5-flash",
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
    temperature=0
)

retriever = get_retriever()


class AgentState(TypedDict):
    question: str
    context: str
    answer: str


def retrieve(state: AgentState):
    documents = retriever.invoke(state["question"])

    context = "\n\n".join(
        document.page_content for document in documents
    )

    return {"context": context}


def decide(state: AgentState):
    prompt = f"""
You are a Knowledge-Based Decision Agent.

Use ONLY the retrieved knowledge below.

Retrieved Knowledge:
{state["context"]}

User Question:
{state["question"]}

Give a clear answer based on the retrieved knowledge.
If the answer is not available, say:
"Information not found in the knowledge base."
"""

    response = llm.invoke(prompt)

    return {"answer": response.content}


workflow = StateGraph(AgentState)

workflow.add_node("retrieve", retrieve)
workflow.add_node("decide", decide)

workflow.add_edge(START, "retrieve")
workflow.add_edge("retrieve", "decide")
workflow.add_edge("decide", END)

app = workflow.compile()


def run_agent(question: str):
    result = app.invoke(
        {
            "question": question,
            "context": "",
            "answer": ""
        }
    )

    return result["answer"]