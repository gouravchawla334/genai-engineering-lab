# Retrieval Augmented Generation

## 1. Core Concepts

- **Large language model:** A neural network trained on large amounts of text to predict and generate language.
- **Parametric knowledge:** Knowledge stored inside a language model's weights and biases.
- **Knowledge cutoff:** The latest information included when a model was trained.
- **Prompt:** Text supplied to a model as instructions or a question.
- **Hallucination:** A confident but false or unsupported model response.
- **Fine-tuning:** Additional training that adapts a pretrained model to a smaller domain-specific data set.
- **In-context learning:** The ability to solve a task by using instructions and examples included in the prompt, without changing model weights.
- **Retrieval augmented generation:** A technique that retrieves relevant external context and adds it to a prompt before text generation.
- **External knowledge base:** A collection of documents, records, or text used as additional information outside the model's weights.
- **Embedding:** A dense vector that represents the meaning of text.
- **Vector store:** A database that stores embeddings and supports similarity search.
- **Retriever:** A component that finds text chunks relevant to a query.

## 2. Why Retrieval Augmented Generation Is Needed

Standard prompting sends a user question to a model and asks the model to answer from parametric knowledge.

```mermaid
flowchart LR
    A[User prompt] --> B[Language model]
    B --> C[Parametric knowledge]
    C --> D[Generated answer]
```

This works in many general situations, but it has limitations:

### Private Data

A model is not trained on a private database, internal document collection, or content hosted behind a company login. Asking directly for private information can produce an incomplete or incorrect answer.

### Recent Information

Every model has a knowledge cutoff. It may not know events or information published after training. Current news, newly released products, and frequently changing records require access to updated sources.

### Hallucination

Models can generate false facts with confidence. Hallucinations occur when the model is uncertain or lacks reliable context.

Fine-tuning can address some of these limitations, but it introduces cost and maintenance problems.

## 3. Fine-Tuning

Fine-tuning adapts a pretrained model to a smaller, domain-specific data set.

The process is conceptually similar to hiring an engineering graduate. General education provides broad knowledge. A company training period provides knowledge about the company's specific systems and tasks.

### Supervised Fine-Tuning

Supervised fine-tuning uses labeled prompt and desired-output pairs.

Example:

```text
Prompt: A company support question
Desired output: The approved support response
```

The model trains on many examples so it learns to produce answers for the target domain.

### Continued Pre-Training

Continued pre-training supplies an unlabeled domain-specific data set.

Example:

```text
Lecture transcript
Product documentation
Internal technical articles
```

The model learns the language and patterns in this data through continued training.

### Additional Techniques

- Reinforcement learning with human feedback
- LoRA
- QLoRA
- Parameter-efficient fine-tuning
- Safety and factuality evaluation

### Fine-Tuning Limitations

- Training large models requires significant computing resources.
- It requires machine learning and data engineering expertise.
- Every significant update may require another training run.
- Removed or outdated information may be difficult to clean from model weights.
- Frequently changing domains require frequent retraining.
- Training data must be collected and maintained.

Fine-tuning adds knowledge to model parameters. Retrieval augmented generation instead supplies relevant external knowledge at query time.

## 4. In-Context Learning

In-context learning is the ability of a sufficiently large model to learn a task by seeing examples or instructions in the prompt.

Example:

```text
I love this phone. It is smooth.
Sentiment: Positive

This app crashes often.
Sentiment: Negative

The camera is excellent.
Sentiment: Positive

Classify this text:
I hate the battery life.
```

The model uses the previous examples and applies the pattern to the final text.

In-context learning is an emergent property. It became practical in very large language models, including GPT-3-scale systems. The paper that popularized this capability is "Language Models are Few-Shot Learners."

### Few-Shot Prompting

Few-shot prompting provides:

- A task instruction
- Several examples
- A new input to solve

It is useful for:

- Sentiment classification
- Named entity recognition
- Small reasoning tasks
- Domain-specific response formatting

Few-shot prompting does not update model weights. It depends on the examples included in the context window.

## 5. From In-Context Learning to Retrieval Augmented Generation

Instead of providing a few examples, a system can provide the exact context needed to answer a query.

Example:

```text
Context:
The lecture transcript section covering gradient descent.

Question:
How does gradient descent perform an optimization step?
```

The model combines:

- Parametric knowledge stored in the model
- External context supplied in the prompt

The final prompt can be written as:

```text
You are a helpful assistant.

Answer the question only from the provided context.
If the context is insufficient, say that you do not know.

Context:
The retrieved lecture text

Question:
How does gradient descent perform an optimization step?
```

This is retrieval augmented generation. It provides relevant external information when the user asks a question.

## 6. Retrieval Augmented Generation Architecture

A basic retrieval augmented generation system has four stages:

1. Indexing
2. Retrieval
3. Augmentation
4. Generation

```mermaid
flowchart LR
    A[Source documents] --> B[Indexing]
    B --> C[Vector store]
    D[User query] --> E[Retriever]
    C --> E
    E --> F[Relevant context]
    D --> G[Prompt assembly]
    F --> G
    G --> H[Language model]
    H --> I[Generated answer]
```

## 7. Stage 1: Indexing

Indexing prepares an external knowledge base so it can be searched efficiently.

### Document Ingestion

Document ingestion loads source knowledge from a data source.

Examples:

- PDF files
- Word documents
- Website pages
- YouTube transcripts
- Database records
- Cloud storage
- Internal knowledge repositories

A document loader reads the source and creates text or document objects in memory.

LangChain document loaders include loaders for PDF files, web pages, YouTube transcripts, and many other sources.

### Text Chunking

A large document is divided into smaller chunks.

Chunking is important because:

- Models have limited context lengths.
- Sending a complete large document is inefficient.
- Semantic search works better on focused text.
- Small chunks improve relevance and retrieval speed.

Chunks should preserve meaning. They should not split a topic abruptly when a useful boundary is available.

Common chunkers include:

- Recursive character text splitter
- Semantic text splitter
- Markdown text splitter
- HTML text splitter
- JSON text splitter

Chunk size and overlap are selected based on the document and embedding model.

### Embedding Generation

Each text chunk is converted into a dense vector that captures semantic meaning.

The process is:

```text
Text chunk -> Embedding model -> Embedding vector
```

Common embedding providers include OpenAI embeddings and open-source sentence transformer models.

The retrieval query must use the same embedding model and vector dimension as the indexed chunks.

### Vector Storage

The system stores:

- The original text chunk
- The embedding vector
- Optional metadata

Examples of metadata include:

- Source file
- Page number
- Video title
- Timestamp
- Document section
- Author

The vector store becomes the external knowledge base.

Common vector stores include local stores such as Chroma and FAISS and managed stores such as Pinecone, Weaviate, Milvus, and Qdrant.

## 8. Stage 2: Retrieval

Retrieval finds the chunks most relevant to the user's query.

The retrieval process is:

1. Convert the user's query into an embedding.
2. Search the vector store for similar embeddings.
3. Rank matching chunks.
4. Return the top chunks as context.

```mermaid
flowchart LR
    A[User query] --> B[Query embedding]
    B --> C[Vector similarity search]
    C --> D[Ranked chunks]
    D --> E[Top chunks]
```

### Basic Similarity Search

The retriever compares the query vector with stored vectors. Cosine similarity or Euclidean distance can measure closeness.

### Advanced Retrieval

Retriever strategies include:

- Maximum marginal relevance
- Contextual compression
- Metadata filtering
- Hybrid keyword and vector search
- Reranking

The retriever returns only the chunks needed to answer the current query. This prevents the prompt from receiving an entire large document.

Example:

```text
Query:
How do we perform an optimization step in gradient descent?

Retrieved chunks:
Definition of gradient descent
The gradient descent update step
An example calculation
```

## 9. Stage 3: Augmentation

Augmentation combines the user query with retrieved context.

The result is a new prompt:

```text
System instruction

Retrieved context

User question
```

The prompt should usually state:

- Answer only from the supplied context.
- Use general knowledge only when allowed.
- Say when the context is insufficient.
- Avoid unsupported claims.
- Cite or reference the source when required.

Example:

```text
You are a helpful assistant.
Answer the question only from the provided context.
If the context is insufficient, say that you do not know.

Context:
Gradient descent updates model parameters using a learning rate and the gradient.

Question:
How does gradient descent perform an optimization step?
```

Augmentation is the bridge between retrieval and generation.

## 10. Stage 4: Generation

The model receives the assembled prompt. It combines:

- Parametric knowledge
- Retrieved context
- User instructions

The model then generates a response.

Grounding the response in retrieved context reduces unsupported claims and makes the answer easier to verify.

## 11. Solving the Three Main Problems

### Private Data

The external knowledge base can contain private documents. Relevant passages become the prompt context. The model can answer questions about that private data without modifying model weights.

### Recent Information

New articles or records can be added to the knowledge base. Their embeddings are stored in the vector store. The model does not need to be retrained for every information update.

### Hallucination

The prompt explicitly requires answers to come from retrieved context. If context is insufficient, the model is instructed to say that it does not know. This does not eliminate hallucination, but it reduces unsupported responses.

## 12. Retrieval Augmented Generation Compared with Fine-Tuning

| Requirement | Fine-Tuning | Retrieval Augmented Generation |
| :--- | :--- | :--- |
| Private data | Learn into model weights | Retrieve from an external knowledge base |
| Recent data | Retraining is often required | Add or update documents |
| Hallucination reduction | Improve through training examples | Ground responses in retrieved context |
| Infrastructure | Training infrastructure and expertise | Loading, chunking, embedding, and retrieval infrastructure |
| Cost | High for large retraining runs | Often lower because model weights remain unchanged |
| Update frequency | Expensive to repeat | Easier to update source documents |

Retrieval augmented generation is often cheaper and easier to maintain than repeatedly fine-tuning a model.

## 13. Strengths

- Uses private or restricted information.
- Supports frequently changing information.
- Reduces some hallucinations.
- Keeps source documents separate from model weights.
- Makes answers easier to trace to source text.
- Supports local and cloud data sources.
- Avoids retraining for every new document.

## 14. Limitations

- Retrieved chunks may be irrelevant.
- Chunk boundaries can remove useful context.
- Large or poorly structured documents reduce search quality.
- Embedding models may miss domain terminology.
- Vector search may retrieve similar text that does not answer the question.
- Source data can be incomplete or incorrect.
- The model can still hallucinate from misleading context.
- Retrieval pipelines require monitoring and evaluation.

Improved retrieval and reranking can address some of these limitations.

## 15. Important RAG Components

The retrieval augmented generation pipeline uses the following components:

| Component | Purpose |
| :--- | :--- |
| Document loader | Reads source data |
| Text splitter | Divides documents into meaningful chunks |
| Embedding model | Converts text into vectors |
| Vector store | Stores and searches text vectors |
| Retriever | Finds relevant chunks for a query |
| Prompt template | Combines instructions, context, and query |
| Language model | Generates the final answer |

## 16. Minimal Example Flow

```text
1. Load two hours of lecture text.
2. Split the text into semantic chunks.
3. Generate an embedding for every chunk.
4. Store text, embeddings, and metadata.
5. Convert a student's question into an embedding.
6. Retrieve chunks about the same topic.
7. Add the retrieved chunks to the prompt.
8. Ask the language model to answer from that context.
9. Return the generated answer.
```
