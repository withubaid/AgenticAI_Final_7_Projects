from typing_extensions import TypedDict

from langgraph.graph import StateGraph, START, END

from agents import (
    planner_agent,
    researcher_agent,
    solver_agent,
    reviewer_agent
)


class AgentState(TypedDict):
    task: str
    plan: str
    research: str
    solution: str
    final_answer: str


def planner_node(state: AgentState):
    return {
        "plan": planner_agent(state["task"])
    }


def researcher_node(state: AgentState):
    return {
        "research": researcher_agent(
            state["task"],
            state["plan"]
        )
    }


def solver_node(state: AgentState):
    return {
        "solution": solver_agent(
            state["task"],
            state["plan"],
            state["research"]
        )
    }


def reviewer_node(state: AgentState):
    return {
        "final_answer": reviewer_agent(
            state["task"],
            state["solution"]
        )
    }


workflow = StateGraph(AgentState)

workflow.add_node("planner", planner_node)
workflow.add_node("researcher", researcher_node)
workflow.add_node("solver", solver_node)
workflow.add_node("reviewer", reviewer_node)

workflow.add_edge(START, "planner")
workflow.add_edge("planner", "researcher")
workflow.add_edge("researcher", "solver")
workflow.add_edge("solver", "reviewer")
workflow.add_edge("reviewer", END)

agent_system = workflow.compile()


def run_multi_agent(task: str):
    result = agent_system.invoke(
        {
            "task": task,
            "plan": "",
            "research": "",
            "solution": "",
            "final_answer": ""
        }
    )

    return result