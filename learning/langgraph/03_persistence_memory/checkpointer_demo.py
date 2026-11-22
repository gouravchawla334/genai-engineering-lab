"""State that survives between invocations using a checkpointer. No API key needed."""
from typing import TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    count: int


def increment(state: State) -> dict:
    return {"count": state.get("count", 0) + 1}


def build_graph():
    builder = StateGraph(State)
    builder.add_node("increment", increment)
    builder.add_edge(START, "increment")
    builder.add_edge("increment", END)
    return builder.compile(checkpointer=MemorySaver())


def main() -> None:
    graph = build_graph()
    thread_a = {"configurable": {"thread_id": "a"}}
    thread_b = {"configurable": {"thread_id": "b"}}

    print("thread a:", graph.invoke({"count": 0}, thread_a))
    print("thread a:", graph.invoke({}, thread_a))   # continues from saved state
    print("thread b:", graph.invoke({"count": 0}, thread_b))  # independent thread


if __name__ == "__main__":
    main()
