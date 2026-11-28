# LangChain Chains

## 1. Core Concepts

- **Chain:** A chain is a pipeline that connects multiple application steps.
- **Pipeline:** A pipeline sends the output of one step to the next step as input.
- **Sequential chain:** Steps run one after another in a fixed order.
- **Parallel chain:** Multiple branches run at the same time.
- **Conditional chain:** One branch runs based on a condition.
- **Prompt component:** A prompt component creates instructions and variables for a model.
- **Model component:** A model component processes a prompt and produces a response.
- **Parser component:** A parser component converts raw model output into text or structured data.
- **LCEL:** LangChain Expression Language is a declarative syntax for combining LangChain components.
- **Pipe operator:** The `|` operator connects the output of one component to the input of another component.
- **Runnable:** A runnable is a standard LangChain component that can be invoked, transformed, or composed.

## 2. Why Chains Are Used

Without a chain, an application may require separate manual operations:

1. Fill a prompt template.
2. Invoke a language model.
3. Extract the text response.
4. Send that text into another prompt.
5. Invoke the model again.
6. Process the final result.

This becomes difficult to maintain as the number of steps grows.

A chain connects these operations into an automatic pipeline. The application provides the initial input, and each component passes its result to the next component.

```mermaid
flowchart LR
    A[Initial input] --> B[Prompt]
    B --> C[Model]
    C --> D[Parser]
    D --> E[Final output]
```

Chains support sequential, parallel, and conditional workflows.

## 3. Basic Chain Structure

A basic chain combines a prompt, a model, and a parser.

```python
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI


prompt = PromptTemplate(
    input_variables=["topic"],
    template="Generate five interesting facts about {topic}",
)

model = ChatOpenAI(model="gpt-4o")
parser = StrOutputParser()

chain = prompt | model | parser

result = chain.invoke({"topic": "Cricket"})
print(result)
```

The pipeline is:

```text
PromptTemplate -> Model -> StringOutputParser
```

1. The prompt template receives the topic.
2. The model receives the generated prompt.
3. The parser converts the response into a plain string.

The chain also supports graph visualization:

```python
chain.get_graph().print_ascii()
```

The graph shows components and the data flow between them.

## 4. Sequential Chains

A sequential chain runs several steps in order. Each step uses the output of the previous step.

```mermaid
flowchart LR
    A[Topic] --> B[First prompt]
    B --> C[Model]
    C --> D[String parser]
    D --> E[Second prompt]
    E --> F[Model]
    F --> G[String parser]
    G --> H[Five-point summary]
```

### Example: Detailed Report and Summary

```python
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI


model = ChatOpenAI(model="gpt-4o")
parser = StrOutputParser()

report_prompt = PromptTemplate(
    input_variables=["topic"],
    template="Generate a detailed report on {topic}",
)

summary_prompt = PromptTemplate(
    input_variables=["text"],
    template="Generate a five-point summary from this text:\n{text}",
)

chain = (
    report_prompt
    | model
    | parser
    | summary_prompt
    | model
    | parser
)

result = chain.invoke({"topic": "Artificial intelligence"})
print(result)
```

The first model call creates a report. The parser converts it into text. The text is sent into the summary prompt. The second model call creates the final summary.

This is a sequential workflow because each stage depends on the previous stage.

## 5. Parallel Chains

A parallel chain sends the same input to multiple branches at the same time.

```mermaid
flowchart LR
    A[Text] --> B[Notes prompt]
    A --> C[Quiz prompt]
    B --> D[Model 1]
    C --> E[Model 2]
    D --> F[Notes]
    E --> G[Quiz]
    F --> H[Merge prompt]
    G --> H
    H --> I[Model 3]
    I --> J[Final document]
```

### Parallel Chain Structure

```python
from langchain_core.runnables import RunnableParallel


parallel_chain = RunnableParallel(
    {
        "notes": notes_prompt | model_one | parser,
        "quiz": quiz_prompt | model_two | parser,
    }
)
```

The dictionary keys name the branches:

```python
{
    "notes": notes_chain,
    "quiz": quiz_chain,
}
```

Each branch receives the input and produces a named result.

### Merge the Parallel Results

```python
merge_prompt = PromptTemplate(
    input_variables=["notes", "quiz"],
    template="""Merge the following notes and quiz into one document.

Notes:
{notes}

Quiz:
{quiz}""",
)

merge_chain = merge_prompt | model_one | parser
```

The complete pipeline is:

```python
chain = parallel_chain | merge_chain

result = chain.invoke({
    "text": "A large document about linear regression",
})

print(result)
```

Parallel chains are useful when independent operations can run from the same source:

- Generate notes and questions from a document.
- Create summaries for multiple audiences.
- Extract topics and sentiment from the same text.
- Compare responses from multiple models.

All branches do not need to use the same model. One branch may use a faster model while another uses a specialized or larger model.

## 6. Conditional Chains

A conditional chain routes input to only one branch. It behaves like an if-else statement.

```mermaid
flowchart LR
    A[Feedback] --> B[Sentiment model]
    B --> C{Positive or negative}
    C -->|Positive| D[Positive response prompt]
    C -->|Negative| E[Negative response prompt]
    D --> F[Final response]
    E --> F
```

### Structured Sentiment Output

The sentiment result should be consistent. Pydantic can limit the result to allowed values.

```python
from typing import Literal
from pydantic import BaseModel, Field
from langchain_core.output_parsers import PydanticOutputParser


class Feedback(BaseModel):
    sentiment: Literal["positive", "negative"] = Field(
        description="Sentiment of the feedback"
    )


sentiment_parser = PydanticOutputParser(
    pydantic_object=Feedback
)
```

This schema allows only `positive` or `negative`.

### Classification Prompt

```python
classification_prompt = PromptTemplate(
    input_variables=["feedback"],
    partial_variables={
        "format_instructions": sentiment_parser.get_format_instructions(),
    },
    template="""Classify the sentiment as positive or negative.

Feedback:
{feedback}

{format_instructions}""",
)

classification_chain = (
    classification_prompt
    | model
    | sentiment_parser
)
```

### Branch Prompt 1: Positive Feedback

```python
positive_prompt = PromptTemplate(
    input_variables=["feedback"],
    template="Write a warm thank-you response to this feedback:\n{feedback}",
)

positive_chain = positive_prompt | model | parser
```

### Branch Prompt 2: Negative Feedback

```python
negative_prompt = PromptTemplate(
    input_variables=["feedback"],
    template="Write an empathetic support response to this feedback:\n{feedback}",
)

negative_chain = negative_prompt | model | parser
```

### Branch Routing

LangChain provides `RunnableBranch` for if-else routing.

```python
from langchain_core.runnables import RunnableBranch, RunnableLambda


branch_chain = RunnableBranch(
    (
        lambda x: x["sentiment"] == "positive",
        positive_chain,
    ),
    (
        lambda x: x["sentiment"] == "negative",
        negative_chain,
    ),
    RunnableLambda(
        lambda x: "Could not determine the sentiment"
    ),
)
```

`RunnableBranch` receives multiple tuples:

1. A condition.
2. The chain to run when the condition is true.

The final argument is the default chain.

Only the first matching branch executes.

### Complete Conditional Chain

```python
chain = classification_chain | branch_chain

positive_result = chain.invoke({
    "feedback": "I love this phone. The battery life is excellent."
})

negative_result = chain.invoke({
    "feedback": "This phone is slow and the customer experience was poor."
})

print(positive_result)
print(negative_result)
```

Conditional chains are useful for:

- Positive and negative feedback workflows.
- Support ticket routing.
- Language detection.
- Valid and invalid document handling.
- Different responses for paid and free accounts.

The routing logic can be later extended to actions such as emails, database updates, notifications, or agent tools.

## 7. Chain Comparison

| Chain Type | Execution | Use Case |
| :--- | :--- | :--- |
| Sequential | One step after another | Report generation followed by summarization |
| Parallel | Multiple branches at the same time | Generate notes and quiz questions from one document |
| Conditional | One matching branch | Route positive or negative feedback |

## 8. Runnable Concept

A runnable is a standard component interface. It can receive input, perform an operation, and return output.

Common runnable operations include:

- `invoke`: Execute with one input.
- `batch`: Execute with multiple inputs.
- `ainvoke`: Execute asynchronously.
- `stream`: Return output as it is generated.

Prompt templates, models, parsers, chains, and custom functions can act as runnables.

LCEL uses runnables to compose components in a pipeline.

Examples of runnable-based composition include:

- `prompt | model`
- `prompt | model | parser`
- `parallel_chain | merge_chain`
- `classification_chain | branch_chain`

### RunnableLambda

`RunnableLambda` converts a Python function into a runnable.

```python
from langchain_core.runnables import RunnableLambda


identity = RunnableLambda(lambda value: value)

result = identity.invoke("hello")
print(result)
```

This is useful for custom transformations that do not have a dedicated LangChain component.

## 9. LCEL Pipe Syntax

The pipe operator makes a chain declarative:

```python
chain = prompt | model | parser
```

This expression has the same general meaning as a pipeline:

```text
prompt output
    -> model input
    -> model output
    -> parser input
    -> final output
```

LCEL also makes it possible to:

- Reuse the same chain with different inputs.
- Add or remove pipeline stages.
- Combine several chains.
- Stream output.
- Run batches.
- Visualize the workflow.

## 10. Combining Chains

Small chains can be assembled into larger workflows.

```python
simple_report_chain = report_prompt | model | parser
summary_chain = summary_prompt | model | parser

complete_chain = simple_report_chain | summary_chain
```

Chains can be nested:

- A sequential chain can contain a prompt and model.
- A parallel chain can contain several sequential chains.
- A merge chain can receive named outputs from a parallel chain.
- A conditional chain can choose between complete branches.

This composition approach keeps the application modular.

## 11. Validation and Edge Cases

- Use Pydantic parsers when a branch depends on exact output values.
- Use default branches for unexpected or unclassified values.
- Keep independent operations in separate parallel branches.
- Name parallel branch outputs clearly.
- Add model validation before database or API writes.
- Use `invoke` for a single input.
- Use `batch` for multiple independent inputs.
- Use graph visualization while developing or debugging a chain.
- Test both branches of conditional workflows.

## 12. Minimal Runnable Example

```python
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI


model = ChatOpenAI(model="gpt-4o")
parser = StrOutputParser()

prompt = PromptTemplate(
    input_variables=["topic"],
    template="Generate five important facts about {topic}",
)

chain = prompt | model | parser

result = chain.invoke({"topic": "Machine learning"})
print(result)
```
