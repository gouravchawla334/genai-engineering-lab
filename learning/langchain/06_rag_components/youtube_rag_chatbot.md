# YouTube RAG Chatbot

## 1. Core Concepts

- **Retrieval augmented generation:** A system retrieves relevant external text and adds it to a model prompt.
- **YouTube transcript:** A time-based text record of speech in a video.
- **Document ingestion:** Loading transcript or document content into application memory.
- **Text chunking:** Dividing a large transcript into smaller, meaningful pieces.
- **Embedding:** A vector that represents the meaning of text.
- **Vector store:** A database that stores embeddings and performs similarity search.
- **Retriever:** A component that receives a query and returns relevant text documents.
- **Augmentation:** Combining a user question with retrieved context.
- **Generation:** Using a language model to create an answer from the prompt.
- **LangChain chain:** A pipeline that connects prompts, models, parsers, retrievers, and functions.

## 2. Project Goal

Build a system that allows a user to ask questions about a YouTube video in real time.

Example queries:

- Are aliens discussed in this video?
- What was said about nuclear fusion?
- Summarize the video in five bullet points.
- Explain the gradient descent section.

The application uses the video's transcript instead of asking the model to rely only on general knowledge.

### Possible Interfaces

| Interface | Approach |
| :--- | :--- |
| Notebook | Load a video ID and ask questions directly |
| Chrome extension | Add a chat panel beside YouTube |
| Streamlit application | Enter a video URL and open a chat interface |

The example implementation focuses on functionality in a notebook. The interface can be added later.

## 3. End-to-End Architecture

```mermaid
flowchart LR
    A[YouTube video ID] --> B[Transcript loader]
    B --> C[Text splitter]
    C --> D[Embedding model]
    D --> E[Vector store]
    F[User question] --> G[Retriever]
    E --> G
    G --> H[Relevant transcript chunks]
    F --> I[Prompt assembly]
    H --> I
    I --> J[Language model]
    J --> K[Answer]
```

The system has four main stages:

1. Indexing
2. Retrieval
3. Prompt augmentation
4. Answer generation

## 4. Stage 1: Load the Transcript

The first step is to obtain a YouTube transcript.

LangChain's YouTube loader can be used, but it may have reliability problems for some videos. A direct transcript API can also retrieve a transcript.

The API needs:

- The YouTube video ID
- The desired transcript language

Use only the video ID, not the complete URL.

Example:

```python
video_id = "J5_-l7WIO_w"
language = "en"
```

Transcript APIs often return timestamped dictionaries:

```python
[
    {
        "text": "Example transcript sentence",
        "start": 7.0,
        "duration": 5.0,
    }
]
```

These values represent:

- The text shown
- When it starts
- How long it remains

The transcript must be combined into one complete string.

```python
full_text = " ".join(
    item["text"] for item in transcript
)
```

Some videos provide captions in only one language. If no English transcript exists, another available language may be selected.

## 5. Stage 2: Split the Transcript

A two-hour transcript is too large to send directly into a prompt.

Use a text splitter to create smaller chunks.

```python
from langchain_text_splitters import RecursiveCharacterTextSplitter


splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
)

chunks = splitter.split_text(full_text)

print(len(chunks))
```

Example settings:

- Chunk size: 1000 characters
- Chunk overlap: 200 characters
- Example result: 168 chunks

Chunk overlap preserves continuity across chunk boundaries.

Different chunk sizes can be tested. A setting that works for one document may not work for every document.

## 6. Stage 3: Create Embeddings

Each chunk is converted into a dense vector.

```python
from langchain_openai import OpenAIEmbeddings


embedding_model = OpenAIEmbeddings(
    model="text-embedding-3-small"
)
```

The embedding model captures the semantic meaning of text.

The transcript chunks must be embedded with the same model used later for query embeddings.

## 7. Stage 4: Store the Chunks

Store the text chunks and their embeddings in a vector store.

FAISS is a simple local option:

```python
from langchain_community.vectorstores import FAISS


vector_store = FAISS.from_texts(
    chunks,
    embedding_model,
)
```

A vector store entry contains:

- Chunk text
- Embedding vector
- Optional metadata
- A document identifier

### Inspect a Stored Chunk

```python
vector_store.docstore.search("0")
```

The identifier may be a string such as `"0"` or `"167"` depending on the vector store implementation.

The vector store now acts as the external knowledge base for the video.

## 8. Stage 5: Create a Retriever

A retriever receives a natural-language query and returns relevant transcript chunks.

```python
retriever = vector_store.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 4},
)
```

The example asks for four similar chunks.

```python
documents = retriever.invoke(
    "What is DeepMind?"
)

print(documents)
```

Retriever behavior:

```text
Input: Natural-language query
Output: List of relevant documents
```

The retriever:

1. Converts the query into an embedding.
2. Compares the query embedding with stored embeddings.
3. Runs similarity search.
4. Returns the top matching chunks.

## 9. Stage 6: Combine Documents

Retriever output is usually a list of document objects.

The application combines their page content into one context string:

```python
def format_documents(documents):
    return "\n\n".join(
        document.page_content
        for document in documents
    )
```

Example result:

```text
First relevant transcript section

Second relevant transcript section

Third relevant transcript section

Fourth relevant transcript section
```

This context represents the information selected to answer the current question.

## 10. Stage 7: Create the Prompt

The prompt includes both:

- Retrieved transcript context
- The user's question

```python
from langchain_core.prompts import PromptTemplate


prompt = PromptTemplate(
    input_variables=["context", "question"],
    template="""You are a helpful assistant.

Answer only from the provided transcript context.
If the context is insufficient, say that you do not know.

Context:
{context}

Question:
{question}
""",
)
```

Explicit instructions reduce unsupported answers.

Create the final prompt:

```python
final_prompt = prompt.invoke({
    "context": context,
    "question": "Are aliens discussed in this video?",
})
```

The prompt is sent to the language model.

## 11. Stage 8: Generate the Answer

Create a language model:

```python
from langchain_openai import ChatOpenAI


model = ChatOpenAI(model="gpt-4o")

response = model.invoke(final_prompt)
print(response.content)
```

The model should use the retrieved context to answer. It should also indicate when the context does not contain enough information.

Example questions:

```python
"Was nuclear fusion discussed in this video?"
"What is discussed about nuclear fusion?"
"Summarize this video in five bullet points."
"Who is Demis?"
```

## 12. Manual Workflow

Without a chain, the workflow is manually assembled:

```python
documents = retriever.invoke(question)
context = format_documents(documents)

final_prompt = prompt.invoke({
    "context": context,
    "question": question,
})

response = model.invoke(final_prompt)
answer = response.content
```

The steps work, but each component must be called explicitly.

## 13. Building a Parallel RAG Chain

The final prompt has two inputs:

- Context
- Question

The context is produced by a retriever. The question passes through unchanged.

```mermaid
flowchart LR
    A[Question] --> B[RunnableParallel]
    B --> C[Retriever]
    C --> D[Document formatter]
    D --> E[Context]
    B --> F[Question pass-through]
```

### Imports

```python
from langchain_core.runnables import (
    RunnableParallel,
    RunnablePassthrough,
    RunnableLambda,
)
from langchain_core.output_parsers import StrOutputParser
```

### Document Formatter as a Runnable

```python
format_documents_runnable = RunnableLambda(format_documents)
```

This allows a Python function to participate in an LCEL chain.

### Parallel Runnable

```python
parallel_chain = RunnableParallel(
    {
        "context": retriever
        | format_documents_runnable,
        "question": RunnablePassthrough(),
    }
)
```

The parallel chain produces a dictionary:

```python
{
    "context": "Retrieved transcript text",
    "question": "User question",
}
```

This dictionary matches the two input variables required by the prompt template.

## 14. Complete RAG Chain

```python
parser = StrOutputParser()

rag_chain = (
    parallel_chain
    | prompt
    | model
    | parser
)
```

Run the complete pipeline:

```python
answer = rag_chain.invoke(
    "Can you summarize this video?"
)

print(answer)
```

### Chain Flow

```mermaid
flowchart LR
    A[Question] --> B[Parallel chain]
    B --> C[Context]
    B --> D[Question]
    C --> E[Prompt]
    D --> E
    E --> F[Language model]
    F --> G[String parser]
    G --> H[Answer]
```

The chain automatically:

- Sends the question to the retriever.
- Retrieves relevant transcript chunks.
- Formats the chunks.
- Creates the prompt.
- Calls the model.
- Converts the model response to a string.

## 15. Retrieval Quality

Retriever quality depends on:

- Transcript accuracy
- Chunk size
- Chunk overlap
- Embedding model
- Search strategy
- Number of returned chunks
- Query clarity

Poor retrieval produces weak answers even when the language model is strong.

## 16. Indexing Improvements

The indexing stage can be improved with:

- Transcript cleaning
- Timestamp removal
- Duplicate text removal
- Translating non-English transcripts
- Semantic text chunking
- Markdown or HTML-aware chunking
- Metadata filtering
- Managed cloud vector stores
- Better embedding models
- Domain-specific embeddings

Automatically generated transcripts may contain errors. Cleaning and validation improve later search quality.

## 17. Retrieval Improvements

### Pre-Retrieval

- Rewrite vague queries.
- Generate multiple query perspectives.
- Expand domain-specific terms.
- Route a query to the correct retriever.

### During Retrieval

- Use maximum marginal relevance.
- Use hybrid keyword and semantic search.
- Apply metadata filters.
- Rerank retrieved documents with a language model.

### Post-Retrieval

- Compress context.
- Remove irrelevant text.
- Preserve only passages needed for the answer.
- Limit prompt token usage.

These improvements reduce noise and help the model stay within its context window.

## 18. Augmentation Improvements

Prompt augmentation can include:

- Strong answer-grounding instructions
- Source citations
- Few-shot examples
- Explicit refusal behavior
- Context window limits
- Safety instructions
- System-specific response formatting

Example grounding instruction:

```text
Use only the supplied context.
Do not create facts that are absent from it.
If the context does not answer the question, say that you do not know.
```

## 19. Generation Improvements

The generation stage can add:

- Source citations
- Response confidence
- Content guardrails
- Output validation
- JSON or structured responses
- Streaming output

A safe application should prevent unsupported or harmful output and validate the final response.

## 20. Evaluation

A RAG system should be evaluated for:

- Faithfulness
- Answer relevance
- Context precision
- Context recall
- Hallucination rate
- Retrieval latency
- Prompt size
- Source traceability

Common evaluation tools include:

- RAGAS
- LangSmith
- Custom test datasets

Evaluation should test every stage:

```mermaid
flowchart LR
    A[Documents] --> B[Chunks]
    B --> C[Retrieved context]
    C --> D[Answer]
```

## 21. Advanced RAG Systems

Advanced systems may include:

- Multimodal retrieval for text, images, and video
- Agentic retrieval with tools and web browsing
- Memory for personalized conversations
- Graph-based retrieval
- Parent-document retrieval
- Self-query retrievers
- Query decomposition
- Corrective retrieval
- Adaptive retrieval

These techniques move beyond a basic vector similarity pipeline.

Advanced RAG is a separate area of study and commonly requires evaluation, routing, reranking, and agent orchestration.

## 22. Minimal Runnable Example

```python
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import (
    RunnableParallel,
    RunnablePassthrough,
    RunnableLambda,
)


text = "A complete YouTube transcript"

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
)

chunks = splitter.split_text(text)
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vector_store = FAISS.from_texts(chunks, embeddings)
retriever = vector_store.as_retriever(search_kwargs={"k": 4})


def format_documents(documents):
    return "\n\n".join(document.page_content for document in documents)


prompt = PromptTemplate(
    input_variables=["context", "question"],
    template="""Answer only from the context.

Context:
{context}

Question:
{question}
""",
)

model = ChatOpenAI(model="gpt-4o")
parser = StrOutputParser()

parallel_chain = RunnableParallel(
    {
        "context": retriever | RunnableLambda(format_documents),
        "question": RunnablePassthrough(),
    }
)

rag_chain = parallel_chain | prompt | model | parser

answer = rag_chain.invoke("Summarize the video.")
print(answer)
```
