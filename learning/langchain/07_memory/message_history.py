"""Simplest form of memory: carry the message list across turns."""
from langchain_core.messages import AIMessage, HumanMessage

from lab_utils.llm import get_chat_model


def main() -> None:
    model = get_chat_model()
    history = []

    for user_input in ["My name is Asha.", "What is my name?"]:
        history.append(HumanMessage(content=user_input))
        reply = model.invoke(history)
        history.append(AIMessage(content=reply.content))
        print(f"User: {user_input}\nAssistant: {reply.content}\n")


if __name__ == "__main__":
    main()
