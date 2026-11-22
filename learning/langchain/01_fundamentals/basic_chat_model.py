"""Prompt template piped into a chat model (prompt | model)."""
from langchain_core.prompts import ChatPromptTemplate

from lab_utils.llm import get_chat_model


def main() -> None:
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "You are a concise technical assistant."),
            ("human", "Explain {topic} in two sentences."),
        ]
    )
    chain = prompt | get_chat_model()
    response = chain.invoke({"topic": "vector embeddings"})
    print(response.content)


if __name__ == "__main__":
    main()
