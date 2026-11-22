"""Pause for human approval and resume. Needs a checkpointer. No API key needed."""
from typing import TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


class State(TypedDict):
    action: str
    status: str


def request_approval(state: State) -> dict:
    decision = interrupt({"question": f"Approve action '{state['action']}'?"})
    return {"status": "approved" if decision == "yes" else "rejected"}


def build_graph():
    builder = StateGraph(State)
    builder.add_node("request_approval", request_approval)
    builder.add_edge(START, "request_approval")
    builder.add_edge("request_approval", END)
    return builder.compile(checkpointer=MemorySaver())


def main() -> None:
    graph = build_graph()
    config = {"configurable": {"thread_id": "demo"}}

    first = graph.invoke({"action": "refund $40", "status": "pending"}, config)
    print("Paused with:", first["__interrupt__"])

    final = graph.invoke(Command(resume="yes"), config)
    print("Final state:", final)


if __name__ == "__main__":
    main()
