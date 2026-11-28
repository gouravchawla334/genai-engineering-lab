# LangChain Components

## 1. Core Concepts

- **LangChain:** An open-source framework for building applications powered by large language models (LLMs).
- **Framework purpose:** LangChain organizes application components, manages interactions between them, and builds efficient processing pipelines with relatively little custom code.
- **LLM:** A large language model trained on large amounts of text data. It learns natural-language understanding and context-aware text generation.
- **Application orchestration:** LangChain coordinates models, prompts, data, memory, tools, and control flow.
- **Model abstraction:** LangChain provides a common interface so applications can switch among LLM providers or model families with minimal code changes.
- **Component-based design:** LangChain applications are usually built by combining a small set of reusable components.

## 2. The Six Main LangChain Components

| Component | Role |
| :--- | :--- |
| Models | Create the interface for sending input to AI models and receiving output |
| Prompts | Form and reuse instructions sent to models |
| Chains | Connect multiple operations into a processing pipeline |
| Memory | Preserve conversation or application context across calls |
| Indexes | Connect an application to external knowledge |
| Agents | Decide actions dynamically, often by selecting and using tools |

## 3. Models

### 3.1 Why Models Are the Central Component

Models are the core interface through which applications interact with AI models. A model converts text, or a prompt containing text, into a generated response.

Before modern LLMs, chatbot development had two major problems:

1. Natural Language Understanding: the chatbot had to identify what the user meant.
2. Context-aware text generation: the chatbot had to produce a relevant reply.

Modern LLMs solve much of both problems because they are trained on broad internet-scale data and learn language patterns, topics, and context.

### 3.2 Deployment and API Challenges

Large LLMs can contain billions of parameters and require substantial storage and compute. Some models are larger than 100 GB, making local execution expensive and impractical for many applications.

Model providers solve this problem by exposing APIs. An application sends a request to an API endpoint, and the provider runs the model and returns a response. This approach:

- Avoids storing a large model on every application server.
- Allows applications to use pay-as-you-go or usage-based pricing.
- Reduces local infrastructure requirements.
- Moves model execution to provider-managed infrastructure.

Different providers expose APIs in different formats. This creates an implementation problem when an application needs to use more than one provider.

### 3.3 Model Abstraction

LangChain reduces provider-specific differences by exposing a common model interface. An application can switch models or providers by changing configuration and usually only a few lines of code.

For example, switching from one provider's text model to another provider's model should not require rebuilding the complete application.

Model abstractions help applications:

- Change providers without rewriting the pipeline.
- Support testing with smaller or cheaper models.
- Replace models when a newer or better model becomes available.
- Avoid provider-specific code throughout the application.

Models can be divided broadly by task:

- **Chat models:** Process conversation messages and return assistant responses.
- **Embedding models:** Convert text into numerical vectors for semantic search.
- **Text generation models:** Produce text from a prompt.

An embedding model is part of the model component, but its output is normally used by the indexes component rather than directly shown to a user.

## 4. Prompts

Prompts instruct a model about what to do. A well-designed prompt provides the model with enough context, role information, input, and output expectations.

A prompt can include:

- The task or instruction.
- Relevant context.
- Input text.
- Desired format.
- Rules or constraints.
- Examples.

Prompt templates allow an application to reuse a prompt while inserting variables dynamically.

```python
from langchain_core.prompts import PromptTemplate

template = PromptTemplate(
    input_variables=["text"],
    template="Translate the following text into English:\n{text}"
)

prompt = template.format(text="LangChain applications use pipelines.")
```

Prompt reuse improves consistency. It also separates model instructions from application logic, making prompts easier to test and update.

## 5. Chains

### 5.1 Definition

A chain is a pipeline of components. A chain sends the output of one stage to the next stage automatically.

For example, an application may:

1. Receive English text.
2. Translate it into Hindi.
3. Generate a short summary from the translated text.

Without a chain, application code must manually extract each stage's output and place it into the next stage's input.

```text
English text
    -> Translate
    -> Hindi translation
    -> Summarize
    -> Final summary
```

With a chain, the intermediate data flow is managed automatically.

```python
chain = translation_chain | summary_chain
result = chain.invoke({"text": "English source text"})
```

The exact LangChain classes and imports may vary by package version, but the pipeline concept remains the same.

### 5.2 Sequential Chains

Sequential chains execute stages in an ordered sequence. The output of each stage becomes the input to the next stage.

```mermaid
flowchart LR
    A[User input] --> B[Stage 1]
    B --> C[Stage 2]
    C --> D[Final result]
```

Sequential chains are useful when each operation depends on the previous operation.

### 5.3 Parallel Chains

Parallel chains execute independent branches at the same time.

For example, an application may send the same incident description to multiple models, collect multiple reports, and then combine them.

```mermaid
flowchart LR
    A[Input topic] --> B[Report model 1]
    A --> C[Report model 2]
    B --> D[Combine reports]
    C --> D
    D --> E[Final report]
```

Parallel chains are useful when independent operations can run concurrently and their results must later be combined.

### 5.4 Conditional Chains

Conditional chains select a branch based on a condition or model result.

For example, if feedback is positive, the application can send a thank-you response. If feedback is negative, it can notify a customer support team.

```mermaid
flowchart LR
    A[Receive feedback] --> B[Classify feedback]
    B -->|Positive| C[Send thank-you response]
    B -->|Negative| D[Notify support team]
```

Conditional chains are useful for routing, moderation, support workflows, and business-rule processing.

## 6. Memory

LLM APIs are normally stateless. A model call does not automatically remember earlier calls unless earlier messages are supplied again.

Memory stores and manages conversation context so an application can refer to earlier questions or answers.

Examples include:

- A chatbot remembering the user's name.
- A support assistant maintaining the topic of the current conversation.
- A workflow preserving decisions made in earlier steps.
- A system restricting memory to the most recent messages.

Memory must be designed carefully:

- Sending the entire conversation increases token usage.
- Older context may become irrelevant.
- Sensitive information may need filtering or secure storage.
- Some applications require session isolation between users.

Typical memory strategies include:

| Strategy | How It Works | Main Tradeoff |
| :--- | :--- | :--- |
| Full conversation history | Sends all previous messages | Complete context but higher cost |
| Buffer window | Keeps only recent messages | Lower cost but loses older context |
| Summarized memory | Stores a summary of earlier conversation | Saves tokens but may lose details |
| Structured memory | Stores named facts or entities | Useful for known fields but requires schema design |

## 7. Indexes and External Knowledge

Indexes connect a language model application to external knowledge sources such as PDFs, websites, databases, document repositories, and private company files.

They solve a knowledge limitation of LLMs: a model cannot answer private or recently added questions unless the relevant information is included in its prompt or training data.

For example, an LLM may answer general questions but cannot reliably know a specific company's leave policy unless that policy is supplied from an external source.

### 7.1 Main Index Components

| Component | Purpose |
| :--- | :--- |
| Document loaders | Load data from files, websites, databases, or other sources |
| Text splitters | Divide documents into manageable chunks |
| Embedding model | Convert text chunks into numerical vectors |
| Vector store | Persist vectors and associated source text |
| Retriever | Find chunks that are semantically relevant to a query |

### 7.2 Retrieval Workflow

```mermaid
flowchart LR
    A[External document] --> B[Document loader]
    B --> C[Text splitter]
    C --> D[Embedding model]
    D --> E[Vector store]
    F[User question] --> G[Query embedding]
    G --> E
    E --> H[Relevant chunks]
    H --> I[Prompt]
    I --> J[LLM response]
```

The normal process is:

1. Load the source document.
2. Split it into smaller chunks.
3. Convert each chunk into an embedding.
4. Store the embeddings and source chunks in a vector store.
5. Convert a user question into an embedding.
6. Retrieve chunks that are semantically close to the question.
7. Place the retrieved chunks into a prompt.
8. Ask the model to produce an answer grounded in that context.

### 7.3 Document Loaders

Document loaders import data into an application. Examples include PDF, text, website, database, and API loaders.

The loader does not decide which content is relevant. It first makes source data available to the rest of the pipeline.

### 7.4 Text Splitters

Large documents must be divided into smaller chunks so retrieval can operate efficiently. Splitting can be based on pages, paragraphs, headings, character limits, or overlapping windows.

Chunk size matters:

- Very small chunks may lose context.
- Very large chunks may include unrelated text.
- Overlap can preserve continuity across chunk boundaries.
- Metadata can track page numbers, source names, dates, or document sections.

### 7.5 Embeddings and Vector Stores

An embedding is a numerical vector that represents the meaning of text. Text with similar meanings tends to produce similar vectors.

A vector store stores embeddings and their source documents for later similarity search. Common vector operations include similarity search and nearest-neighbor retrieval.

Semantic search is approximate; it finds text with similar meaning rather than exact keyword matches. The quality of retrieval depends on chunking, embeddings, metadata, and the search configuration.

### 7.6 Retrievers

A retriever is the interface that takes a user query and returns relevant document chunks.

Retrievers can use:

- Pure vector similarity search.
- Keyword and vector search together.
- Metadata filters.
- Re-ranking.
- Repeated or multi-query retrieval.

Retrieval results become context for the model. If the retriever selects weak or irrelevant chunks, the model has weak context and may answer poorly.

## 8. Agents

Agents decide what to do next instead of following one fixed pipeline.

An agent can:

- Interpret a goal.
- Select a tool or action.
- Inspect the tool result.
- Decide whether to continue.
- Produce a final response.

```mermaid
flowchart LR
    A[User goal] --> B[Agent]
    B --> C{Action needed}
    C -->|Yes| D[Select tool]
    D --> E[Execute tool]
    E --> F[Observe result]
    F --> B
    C -->|No| G[Final response]
```

### 8.1 Tools

A tool is an external function or service that an agent may use. Examples include:

- Search tools.
- Database queries.
- Calculators.
- API calls.
- File operations.
- Email or ticket systems.

The agent chooses from available tools based on the task and current state. Tool descriptions should clearly state what the tool does and what arguments it expects.

### 8.2 Agent Behavior

An agent loop is not guaranteed to stop immediately or succeed. Production systems should use limits and validation:

- Maximum number of steps.
- Allowed tools.
- Input validation.
- Output validation.
- Timeout controls.
- Authorization checks.
- Human approval for risky actions.

Agents are useful for open-ended tasks but add more uncertainty than fixed chains. A fixed chain is usually preferable when the required workflow is predictable.

## 9. Component Relationships

The six components are often combined in one application:

- A prompt defines the model instruction.
- A model generates text or embeddings.
- A chain defines the processing flow.
- Memory supplies conversation context.
- Indexes retrieve relevant external knowledge.
- An agent dynamically chooses tools or actions.

```mermaid
flowchart LR
    A[User request] --> B[Prompt]
    B --> C[Model]
    C --> D[Chain]
    D --> E[Final response]
    F[Memory] --> D
    G[Index and retriever] --> D
    H[Agent and tools] --> D
```

## 10. Choosing the Correct Component

| Requirement | Use |
| :--- | :--- |
| Call an AI model | Models |
| Format reusable instructions | Prompts |
| Execute dependent stages in order | Sequential chain |
| Execute independent stages concurrently | Parallel chain |
| Choose branches based on conditions | Conditional chain |
| Preserve earlier conversation context | Memory |
| Search private documents or databases | Indexes and retrievers |
| Dynamically select tools and actions | Agent |

Fixed chains are easier to test and reason about when the workflow is known. Agents are more flexible but require stronger limits, monitoring, and safety controls.

## 11. Practical Design Principles

- Start by defining the user goal and final output.
- Break the workflow into independent components.
- Keep prompts explicit and easy to test.
- Use retrieval for information outside the model's training or current context.
- Use memory only where conversation state is necessary.
- Use fixed chains for predictable workflows.
- Use agents only when dynamic tool selection provides real benefit.
- Store source metadata with retrieved content.
- Validate model output before performing external actions.
- Limit agent steps and restrict available tools in production.
