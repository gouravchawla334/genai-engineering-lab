# Structured Output in LangChain

## 1. Core Concepts

- **Unstructured output:** A language model normally returns free-form text. Text is easy for people to read, but programs cannot reliably locate fields, types, or repeated values in it.
- **Structured output:** The model returns data in a well-defined format such as JSON or a Python object. The format makes it possible for applications, databases, APIs, and tools to consume the result.
- **Schema:** A schema describes the names, types, and constraints of the data to be returned. It is the contract between the model and the application.
- **Structured data:** JSON objects can represent fields and nested values. Python applications commonly convert that data into dictionaries or validated objects.
- **Data extraction:** Structured output turns unstructured text such as resumes or reviews into fields that can be stored or processed.
- **API integration:** Structured output allows an application to expose model-derived data through interfaces such as Flask or FastAPI.
- **Agent tools:** Agents use structured output to identify tool names and arguments. A calculator, for example, needs numeric values rather than free-form instructions.

## 2. Structured Output Methods

| Method | Main Purpose | Validation | Typical Use |
| :--- | :--- | :--- | :--- |
| TypedDict | Describe a Python dictionary schema | No runtime validation | Small Python-only applications that need type hints |
| Pydantic | Define schemas and validate parsed values | Strong runtime validation | Production Python applications |
| JSON Schema | Describe data in a language-independent format | Supported by conforming tools | Projects that share schemas across languages |

## 3. Architecture and Workflow

```mermaid
flowchart LR
    A[Application prompt] --> B[Language model]
    B --> C[Structured output mode]
    C --> D[Schema validation]
    D --> E[Python dictionary or Pydantic object]
    E --> F[Database, API, or agent tool]
```

The normal model workflow receives text and returns text. For structured output, the application supplies a schema before invoking the model. The model uses that schema to generate a result with predictable field names and types. When Pydantic is used, invalid values can be rejected instead of passing silently into the application.

## 4. TypedDict

A TypedDict describes the required keys and value types in a Python dictionary. It improves editor type hints and makes a data contract visible to developers.

```python
from typing import TypedDict


class Person(TypedDict):
    name: str
    age: int


person: Person = {
    "name": "Nitish",
    "age": 32,
}
```

TypedDict is a development aid. It does not enforce types at runtime. A wrong value such as a string in an integer field can still be accepted by Python.

### TypedDict with LangChain

```python
from typing import TypedDict
from langchain_openai import ChatOpenAI


class Review(TypedDict):
    summary: str
    sentiment: str


model = ChatOpenAI(model="gpt-4o")
structured_model = model.with_structured_output(Review)

review = "The battery is excellent, but the display is dim."
result = structured_model.invoke(review)

print(result)
print(result["summary"])
print(result["sentiment"])
```

The `with_structured_output` call receives the schema and creates a model wrapper. Invoking the wrapper requests the same kind of structured result as invoking the original model, but the result follows the supplied TypedDict contract.

## 5. Pydantic

Pydantic provides runtime data validation and parsing. It is useful when the model or another system must produce data that satisfies field types and constraints.

```python
from pydantic import BaseModel
from typing import Optional


class Student(BaseModel):
    name: str = "Unknown"
    age: Optional[int] = None


student = Student(name="Nitish", age=32)
print(student.name)
print(student.age)
```

Pydantic raises a validation error when data does not satisfy the model. This differs from TypedDict, which provides only type hints.

### Common Pydantic Features

- Set default values for fields that may be missing.
- Use `Optional[T]` for fields that may contain `None`.
- Allow Pydantic to convert a valid value from one compatible type to another, such as a numeric string to an integer.
- Use `EmailStr` for email validation.
- Use `Field` to set constraints, defaults, descriptions, minimum values, maximum values, or regular expressions.
- Convert a model to a dictionary with `model_dump()`.
- Convert a model to JSON with `model_dump_json()`.

```python
from pydantic import BaseModel, Field
from typing import Optional


class Student(BaseModel):
    name: str
    cgpa: float = Field(
        default=5.0,
        ge=0,
        le=10,
        description="CGPA of the student on a scale from 0 to 10",
    )
    email: Optional[str] = Field(
        default=None,
        description="Email address of the student",
    )
```

Constraints protect the application before invalid data reaches databases or business logic.

### Pydantic with LangChain

```python
from typing import Literal, Optional
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI


class Review(BaseModel):
    key_themes: list[str] = Field(
        description="Main topics discussed in the review"
    )
    summary: str = Field(
        description="Brief summary of the review"
    )
    sentiment: Literal["positive", "negative"] = Field(
        description="Overall sentiment of the review"
    )
    pros: Optional[list[str]] = Field(
        default=None,
        description="Advantages mentioned in the review",
    )
    cons: Optional[list[str]] = Field(
        default=None,
        description="Disadvantages mentioned in the review",
    )


model = ChatOpenAI(model="gpt-4o")
structured_model = model.with_structured_output(Review)

review = "The battery lasts all day and charging is fast, but the display is dim."
result = structured_model.invoke(review)

print(result)
print(result.summary)
print(result.sentiment)
```

The result is a Pydantic object. Access fields with attributes such as `result.summary`. Use `result.model_dump()` to obtain a Python dictionary or `result.model_dump_json()` to obtain JSON.

## 6. JSON Schema

JSON Schema is a language-independent way to describe structured data. It is useful when Python and JavaScript, or other languages, share the same schema.

```python
review_schema = {
    "title": "Review",
    "description": "Structured product review",
    "type": "object",
    "properties": {
        "key_themes": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Main topics discussed in the review",
        },
        "summary": {
            "type": "string",
            "description": "Brief summary of the review",
        },
        "sentiment": {
            "type": "string",
            "enum": ["positive", "negative"],
            "description": "Overall sentiment of the review",
        },
        "pros": {
            "type": ["array", "null"],
            "items": {"type": "string"},
            "description": "Advantages mentioned in the review",
        },
        "cons": {
            "type": ["array", "null"],
            "items": {"type": "string"},
            "description": "Disadvantages mentioned in the review",
        },
    },
    "required": ["key_themes", "summary", "sentiment"],
}
```

Pass the dictionary directly to `with_structured_output`:

```python
model = ChatOpenAI(model="gpt-4o")
structured_model = model.with_structured_output(review_schema)

result = structured_model.invoke("The battery lasts all day, but the screen is dim.")
print(result)
print(result["summary"])
```

JSON Schema output is normally returned as a Python dictionary. TypedDict also returns a dictionary, while Pydantic returns a validated Pydantic object.

## 7. Practical Use Cases

### Data Extraction

Extract fields from resumes, invoices, customer records, or support requests and insert them into a database.

Example fields:

- Candidate name
- Previous company
- Education marks
- Skills
- Years of experience

### API Creation

Convert a product review into a structured API response. Example fields include topics, pros, cons, summary, and overall sentiment.

### Agent Tools

Convert a natural-language request into exact tool arguments. For example, in a request to find the square root of 2, the model extracts:

- Operation: square root
- Number: 2

The application can then call the calculator tool using those values.

## 8. Choosing a Method

| Situation | Recommended Method |
| :--- | :--- |
| A Python-only project needs editor hints | TypedDict |
| Runtime validation or field constraints are required | Pydantic |
| Values must have defaults or be optional | Pydantic |
| A schema must be shared across programming languages | JSON Schema |
| The application needs cross-language data contracts | JSON Schema |

Pydantic is a common default for Python applications because it combines a clear schema with runtime validation.

## 9. Model Support and Modes

LangChain's `with_structured_output` method provides two common output modes.

| Mode | When to Use |
| :--- | :--- |
| `json_mode` | The model should directly produce data in JSON format |
| `function_calling` | The model output should represent arguments for a function or tool |

Example:

```python
structured_model = model.with_structured_output(
    Review,
    method="json_mode",
)
```

Function calling is useful for agents and tool execution because the model is asked to produce arguments for a named operation.

OpenAI models commonly support function calling and structured output. JSON mode is also supported by many providers, including models that work with JSON-based structured responses. Model and provider capabilities vary, so test the selected model.

For an open-source model that does not support structured output natively, `with_structured_output` may fail. In that case, use an output parser or another parsing strategy supported by LangChain.

## 10. Validation and Edge Cases

- Use optional fields for values that may be absent.
- Provide descriptions for fields so the model understands the purpose of each value.
- Use `Literal` or enums to restrict categorical values.
- Use Pydantic constraints for numeric ranges and string patterns.
- Validate phone numbers or email addresses with appropriate formats.
- Do not assume that a schema alone proves every business rule. Add application checks for rules that require domain knowledge.
- Convert Pydantic objects to dictionaries or JSON before storing them in a system that requires that format.
- Verify model support before selecting a structured output mode.

## 11. Minimal Runnable Example

```python
from typing import Literal
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI


class Review(BaseModel):
    summary: str = Field(description="Brief summary of the review")
    sentiment: Literal["positive", "negative"] = Field(
        description="Overall sentiment"
    )


model = ChatOpenAI(model="gpt-4o")
structured_model = model.with_structured_output(Review)

text = "The phone battery lasts all day, but the camera is disappointing."
result = structured_model.invoke(text)

print(result.summary)
print(result.sentiment)
```
