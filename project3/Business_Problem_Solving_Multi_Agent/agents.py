import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from tools import calculate, analyze_text


load_dotenv()

llm = ChatOpenAI(
    model="google/gemini-2.5-flash",
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
    temperature=0
)


def planner_agent(task: str) -> str:
    prompt = f"""
You are the Planner Agent.

Break the following user task into clear steps.
Do not solve the task.

Task:
{task}
"""

    return llm.invoke(prompt).content


def researcher_agent(task: str, plan: str) -> str:
    prompt = f"""
You are the Research Agent.

Analyze the task and the plan.
Identify the important information required to solve it.

Task:
{task}

Plan:
{plan}
"""

    return llm.invoke(prompt).content


def solver_agent(task: str, plan: str, research: str) -> str:
    prompt = f"""
You are the Solver Agent.

Solve the user's task using the plan and research.

Task:
{task}

Plan:
{plan}

Research:
{research}

Return a clear final solution.
"""

    return llm.invoke(prompt).content


def reviewer_agent(task: str, solution: str) -> str:
    prompt = f"""
You are the Reviewer Agent.

Review the solution for correctness, clarity and completeness.

Original Task:
{task}

Solution:
{solution}

If the solution is good, return it.
If improvements are required, provide the corrected solution.
"""

    return llm.invoke(prompt).content