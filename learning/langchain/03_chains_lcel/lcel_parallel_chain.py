"""Run two chains in parallel and combine the results."""
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableParallel

from lab_utils.llm import get_chat_model


def main() -> None:
    model = get_chat_model()
    parser = StrOutputParser()

    notes_chain = (
        ChatPromptTemplate.from_template("Write short notes on: {topic}") | model | parser
    )
    quiz_chain = (
        ChatPromptTemplate.from_template("Write 3 quiz questions on: {topic}") | model | parser
    )

    parallel = RunnableParallel(notes=notes_chain, quiz=quiz_chain)
    result = parallel.invoke({"topic": "text splitters in RAG"})
    print("NOTES:\n", result["notes"])
    print("\nQUIZ:\n", result["quiz"])


if __name__ == "__main__":
    main()
