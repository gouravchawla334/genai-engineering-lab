"""Conditional routing based on state. No API key needed."""
from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    score: int
    verdict: str


def evaluate(state: State) -> dict:
    return {}


def route(state: State) -> Literal["approve", "reject"]:
    return "approve" if state["score"] >= 60 else "reject"


def approve(state: State) -> dict:
    return {"verdict": "approved"}


def reject(state: State) -> dict:
    return {"verdict": "rejected"}


def build_graph():
    builder = StateGraph(State)
    builder.add_node("evaluate", evaluate)
    builder.add_node("approve", approve)
    builder.add_node("reject", reject)
    builder.add_edge(START, "evaluate")
    builder.add_conditional_edges("evaluate", route)
    builder.add_edge("approve", END)
    builder.add_edge("reject", END)
    return builder.compile()


def main() -> None:
    graph = build_graph()
    for score in (45, 82):
        print(score, "->", graph.invoke({"score": score, "verdict": ""}))


if __name__ == "__main__":
    main()
