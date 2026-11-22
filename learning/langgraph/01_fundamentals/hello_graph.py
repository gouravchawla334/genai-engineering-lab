"""Smallest useful LangGraph: typed state, two nodes, linear edges. No API key needed."""
from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    text: str
    word_count: int


def clean_text(state: State) -> dict:
    return {"text": state["text"].strip().lower()}


def count_words(state: State) -> dict:
    return {"word_count": len(state["text"].split())}


def build_graph():
    builder = StateGraph(State)
    builder.add_node("clean_text", clean_text)
    builder.add_node("count_words", count_words)
    builder.add_edge(START, "clean_text")
    builder.add_edge("clean_text", "count_words")
    builder.add_edge("count_words", END)
    return builder.compile()


def main() -> None:
    graph = build_graph()
    print(graph.invoke({"text": "  LangGraph Makes Workflows Explicit  ", "word_count": 0}))


if __name__ == "__main__":
    main()
