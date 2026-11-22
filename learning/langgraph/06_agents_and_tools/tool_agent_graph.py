"""Tool-calling agent loop built manually with LangGraph."""
from langchain_core.tools import tool
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from lab_utils.llm import get_chat_model


@tool
def get_word_length(word: str) -> int:
    """Return the number of characters in a word."""
    return len(word)


def build_graph():
    tools = [get_word_length]
    model = get_chat_model().bind_tools(tools)

    def call_model(state: MessagesState) -> dict:
        return {"messages": [model.invoke(state["messages"])]}

    builder = StateGraph(MessagesState)
    builder.add_node("agent", call_model)
    builder.add_node("tools", ToolNode(tools))
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", tools_condition, {"tools": "tools", END: END})
    builder.add_edge("tools", "agent")
    return builder.compile()


def main() -> None:
    graph = build_graph()
    result = graph.invoke({"messages": [("user", "How many letters are in 'orchestration'?")]})
    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()
