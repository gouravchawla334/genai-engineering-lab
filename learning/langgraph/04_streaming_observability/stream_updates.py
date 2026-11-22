"""Stream per-node updates while a graph runs. No API key needed."""
from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    value: int


def add_one(state: State) -> dict:
    return {"value": state["value"] + 1}


def double(state: State) -> dict:
    return {"value": state["value"] * 2}


def build_graph():
    builder = StateGraph(State)
    builder.add_node("add_one", add_one)
    builder.add_node("double", double)
    builder.add_edge(START, "add_one")
    builder.add_edge("add_one", "double")
    builder.add_edge("double", END)
    return builder.compile()


def main() -> None:
    graph = build_graph()
    for update in graph.stream({"value": 3}, stream_mode="updates"):
        print(update)


if __name__ == "__main__":
    main()
