"""Split a document into overlapping chunks. Runs without any API key."""
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

DATA_FILE = Path(__file__).resolve().parents[3] / "data" / "sample_document.txt"


def main() -> None:
    text = DATA_FILE.read_text(encoding="utf-8")
    splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)
    chunks = splitter.split_text(text)

    print(f"Total chunks: {len(chunks)}")
    for i, chunk in enumerate(chunks, start=1):
        print(f"\n--- chunk {i} ({len(chunk)} chars) ---\n{chunk}")


if __name__ == "__main__":
    main()
