"""Define a custom tool and inspect the tool call the model produces."""
from langchain_core.tools import tool

from lab_utils.llm import get_chat_model


@tool
def multiply(a: int, b: int) -> int:
    """Multiply two integers."""
    return a * b


def main() -> None:
    model = get_chat_model().bind_tools([multiply])
    response = model.invoke("What is 12 multiplied by 7?")
    print("Tool calls requested by the model:", response.tool_calls)

    for call in response.tool_calls:
        print("Tool result:", multiply.invoke(call["args"]))


if __name__ == "__main__":
    main()
