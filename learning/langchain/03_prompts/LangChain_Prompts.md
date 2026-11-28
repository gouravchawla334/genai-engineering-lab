# LangChain Prompts, Prompt Templates, Chat Prompt Templates, and Messages

## 1. Core Concepts

- **Prompt:** Any instruction or input sent to an LLM. Most applications use text prompts, although models may also accept images, audio, or video.
- **Prompt Sensitivity:** Small changes in prompt wording can significantly change the model's output.
- **Prompt Engineering:** The practice of designing prompts to consistently produce useful outputs.
- **Text-Based Prompts:** The most common type of prompt in current LLM applications.
- **Multimodal Prompts:** Prompts that may include text, images, audio, or video.

### Temperature Parameter

Temperature controls output randomness.

| Temperature | Behavior | Typical Use |
| :--- | :--- | :--- |
| Near 0 | Very deterministic | Question answering, business workflows, classification |
| Around 1 to 2 | More creative and varied | Story writing, brainstorming, creative tasks |

Important behavior:

- Same input + temperature near 0 -> nearly identical outputs.
- Same input + higher temperature -> different outputs across runs.

Example:

```python
model = ChatOpenAI(temperature=0)
response = model.invoke("Write a five-line poem on cricket")
```

## 2. Static vs Dynamic Prompts

### Static Prompts

A static prompt is hardcoded and sent directly to the model.

```python
response = model.invoke(
    "Write a five-line poem on cricket"
)
```

#### Advantages

- Simple to write.
- Useful for experiments.

#### Problems

- Users have too much control over prompt structure.
- Inconsistent outputs.
- Typing mistakes can affect results.
- User experience becomes unpredictable.

### Dynamic Prompts

A dynamic prompt contains placeholders that are filled at runtime.

Example template:

```text
Please summarize the research paper titled {paper_input}
using the following style: {style_input}
and length: {length_input}
```

Users only provide specific values:

- Paper name
- Explanation style
- Summary length

Benefits:

- Better consistency
- Better user experience
- Reduced prompt mistakes
- Easier control over model behavior

## 3. PromptTemplate in LangChain

`PromptTemplate` is used to create dynamic text prompts.

### Creating a Prompt Template

```python
from langchain_core.prompts import PromptTemplate

template = PromptTemplate(
    template="""
    Summarize {paper_input}
    Style: {style_input}
    Length: {length_input}
    """,
    input_variables=[
        "paper_input",
        "style_input",
        "length_input"
    ]
)
```

### Filling a Template

```python
prompt = template.invoke({
    "paper_input": "Attention Is All You Need",
    "style_input": "Code-Oriented",
    "length_input": "Medium"
})
```

### Sending the Prompt to a Model

```python
result = model.invoke(prompt)
```

## 4. Why Use PromptTemplate Instead of f-Strings?

Both approaches can generate dynamic text.

Example using f-strings:

```python
prompt = f"""
Summarize {paper}
Style: {style}
Length: {length}
"""
```

LangChain's PromptTemplate provides additional benefits.

### Benefit 1: Validation

PromptTemplate can validate placeholders.

Common errors detected:

- Missing variables
- Extra variables
- Incorrect placeholder names

This helps catch problems during development.

### Benefit 2: Reusability

Templates can be saved and reused.

```python
template.save("template.json")
```

Load later:

```python
from langchain_core.prompts import load_prompt

prompt_template = load_prompt(
    "template.json"
)
```

### Benefit 3: Integration with LangChain

PromptTemplate works naturally with LangChain components such as chains.

```python
chain = prompt_template | model

result = chain.invoke({
    "paper_input": "Attention Is All You Need",
    "style_input": "Simple",
    "length_input": "Short"
})
```

## 5. Building an LLM Application Workflow

A common workflow:

```mermaid
flowchart LR
    A[User Input] --> B[Prompt Creation]
    B --> C[LLM]
    C --> D[Response]
    D --> E[Display Result]
```

Example research assistant UI:

1. User selects a paper.
2. User selects explanation style.
3. User selects summary length.
4. Application builds prompt.
5. Prompt is sent to the LLM.
6. Response is displayed.

## 6. Building a Basic Chatbot

A simple chatbot continuously accepts user input.

```python
while True:
    user_input = input("You: ")

    if user_input == "exit":
        break

    result = model.invoke(user_input)

    print(result.content)
```

### Limitation

The model cannot remember previous messages.

Example:

```text
User: Which is greater, 2 or 0?
AI: 2

User: Multiply the bigger number by 10.
```

Without conversation history, the model may not know which number was previously discussed.

## 7. Chat History

To maintain context, the application stores conversation history.

```python
chat_history = []
```

Add user messages:

```python
chat_history.append(user_input)
```

Send full history:

```python
result = model.invoke(chat_history)
```

Add model responses:

```python
chat_history.append(result.content)
```

### Benefits

- Maintains context.
- Supports multi-turn conversations.
- Produces more accurate responses.

## 8. LangChain Message Types

LangChain provides three message types.

| Message Type | Purpose | Example |
| :--- | :--- | :--- |
| SystemMessage | Defines behavior and rules | You are a helpful assistant |
| HumanMessage | User input | What is LangChain? |
| AIMessage | Model response | LangChain is a framework... |

### HumanMessage

Represents user instructions.

```python
HumanMessage(
    content="What is LangChain?"
)
```

### AIMessage

Represents model responses.

```python
AIMessage(
    content="LangChain is a framework"
)
```

### SystemMessage

Defines overall assistant behavior.

```python
SystemMessage(
    content="You are a helpful assistant"
)
```

## 9. Message-Based Conversation Structure

```mermaid
flowchart LR
    A[System Message] --> B[Human Message]
    B --> C[AI Message]
    C --> D[Human Message]
    D --> E[AI Message]
```

Example:

```python
messages = [
    SystemMessage(
        content="You are a helpful assistant"
    ),
    HumanMessage(
        content="Tell me about LangChain"
    )
]

result = model.invoke(messages)
```

## 10. Single Message vs List of Messages

| Approach | Usage | Example Scenario |
| :--- | :--- | :--- |
| Single Message | One-time task | Summarize a document |
| List of Messages | Ongoing conversation | Chatbot |

### Single Message Flow

```mermaid
flowchart LR
    A[Prompt] --> B[LLM] --> C[Response]
```

### Multi-Message Flow

```mermaid
flowchart LR
    A[System Message] --> B[Conversation History]
    B --> C[Current User Message]
    C --> D[LLM Response]
```

## 11. ChatPromptTemplate

`ChatPromptTemplate` is used when working with multiple messages and dynamic content.

### Example

```python
from langchain_core.prompts import ChatPromptTemplate

chat_template = ChatPromptTemplate([
    (
        "system",
        "You are a helpful {domain} expert"
    ),
    (
        "human",
        "Explain {topic} in simple terms"
    )
])
```

Fill placeholders:

```python
prompt = chat_template.invoke({
    "domain": "cricket",
    "topic": "Doosra"
})
```

Generated structure:

```text
System: You are a helpful cricket expert
Human: Explain Doosra in simple terms
```

### PromptTemplate vs ChatPromptTemplate

| Feature | PromptTemplate | ChatPromptTemplate |
| :--- | :--- | :--- |
| Input Style | Single prompt | Multiple messages |
| Use Case | Single request | Chat applications |
| Supports Roles | No | Yes |
| Supports Chat History | Limited | Yes |

## 12. Message Placeholder

A Message Placeholder is a special placeholder used inside ChatPromptTemplate.

It allows an entire set of messages to be inserted dynamically at runtime.

### Why It Is Needed

Real chat applications must remember previous conversations.

Examples:

- Customer support bots
- Refund tracking systems
- Virtual assistants
- Long-running conversations

### Example Scenario

Past conversation:

```text
User: I want a refund for order 12345.
AI: Refund request initiated.
```

Later:

```text
User: Where is my refund?
```

The latest question only makes sense if earlier messages are available.

### Message Placeholder Example

```python
from langchain_core.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder
)
```

```python
chat_template = ChatPromptTemplate([
    (
        "system",
        "You are a customer support agent"
    ),
    MessagesPlaceholder(
        variable_name="chat_history"
    ),
    (
        "human",
        "{query}"
    )
])
```

Runtime:

```python
prompt = chat_template.invoke({
    "chat_history": old_messages,
    "query": "Where is my refund?"
})
```

### Workflow

```mermaid
flowchart LR
    A[Load Chat History] --> B[Insert Using MessagesPlaceholder]
    B --> C[Add Current Query]
    C --> D[Final Prompt]
    D --> E[LLM]
```

## 13. Storing and Reloading Chat History

General flow:

1. User sends messages.
2. Messages are stored in a database or file.
3. User returns later.
4. Previous chat history is loaded.
5. Chat history is inserted using a Message Placeholder.
6. Current query is added.
7. LLM receives full conversation context.

This enables continuity across sessions.

## 14. Architectural Overview

```mermaid
flowchart TD
    A[User Interface]
    B[Dynamic Prompt Creation]
    C[PromptTemplate or ChatPromptTemplate]
    D[Chat History]
    E[LLM]
    F[Response]

    A --> B
    B --> C
    D --> C
    C --> E
    E --> F
```

## 15. Key Design Principles

- Prefer dynamic prompts over fully user-written prompts in production applications.
- Use PromptTemplate for dynamic single-message prompts.
- Use ChatPromptTemplate for dynamic multi-message conversations.
- Store conversation history for contextual interactions.
- Label conversation entries using SystemMessage, HumanMessage, and AIMessage.
- Use MessagesPlaceholder to inject chat history efficiently.
- Keep temperature low when consistent outputs are required.
- Use higher temperature values when creative variation is desired.
- Reuse prompt templates whenever possible.
- Leverage LangChain templates because they integrate cleanly with chains and other ecosystem components.
