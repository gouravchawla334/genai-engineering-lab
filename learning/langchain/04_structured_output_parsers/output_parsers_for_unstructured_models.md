# LangChain Output Parsers For Model that not support structured output directly

## 1. Core Concepts

- **Structured output:** An application receives model data in a predictable format instead of unrestricted text.
- **Output parser:** A LangChain component converts a raw model response into a usable Python or JSON value.
- **Can model:** A model that has native structured-output support can return structured data when instructed.
- **Cannot model:** An open-source or other model may not support structured output directly. Output parsers provide a practical conversion layer for these models.
- **Schema:** A schema describes the fields, types, and allowed values in a response.
- **Validation:** Validation confirms that parsed values satisfy the required types and constraints.
- **Format instructions:** Some parsers provide instructions that describe the expected response format. These instructions are inserted into the prompt.
- **Chain:** A chain connects components in sequence, such as prompt, model, and parser.

## 2. Why Output Parsers Are Needed

Model responses can contain:

- Text
- Token usage
- Completion metadata
- JSON candidates
- Additional provider-specific data

An application usually needs only the final answer or a specific field. An output parser separates that answer from provider metadata and can convert the text into a reusable data format.

Output parsers can be combined with both:

- Models that support native structured output
- Models that do not support native structured output

## 3. Architecture and Workflow

```mermaid
flowchart LR
    A[Prompt template] --> B[Language model]
    B --> C[Raw response]
    C --> D[Output parser]
    D --> E[String, dictionary, list, or Pydantic object]
    E --> F[Application, database, API, or tool]
```

When using a chain, LangChain passes the output of each component to the next component:

```mermaid
flowchart LR
    A[Prompt template] --> B[Model]
    B --> C[Output parser]
```

## 4. String Output Parser

`StringOutputParser` converts a model response into a plain string. It is mainly used to remove response metadata and expose the generated text.

```python
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI


model = ChatOpenAI(model="gpt-4o")
parser = StrOutputParser()

template = PromptTemplate(
    input_variables=["topic"],
    template="Write a detailed report on {topic}",
)

chain = template | model | parser
result = chain.invoke({"topic": "Black holes"})
print(result)
```

The pipe syntax means that each stage receives the output of the previous stage:

```text
PromptTemplate -> Model -> StringOutputParser
```

Without a parser, an application may need to access fields such as `response.content`. A string parser makes the output directly usable in another prompt or component.

### Multi-Step String Chain

```python
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI


model = ChatOpenAI(model="gpt-4o")
parser = StrOutputParser()

report_template = PromptTemplate(
    input_variables=["topic"],
    template="Write a detailed report on {topic}",
)

summary_template = PromptTemplate(
    input_variables=["text"],
    template="Write a five-line summary of the following text:\n{text}",
)

chain = (
    report_template
    | model
    | parser
    | summary_template
    | model
    | parser
)

result = chain.invoke({"topic": "Black holes"})
print(result)
```

This chain first creates a detailed report, then sends the parsed report to a second prompt for summarization.

**Use when:** The application needs a plain text response or a text response for another stage in a chain.

## 5. JSON Output Parser

`JsonOutputParser` asks the model to return JSON and converts the response into a Python dictionary.

```python
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI


model = ChatOpenAI(model="gpt-4o")
parser = JsonOutputParser()

template = PromptTemplate(
    input_variables=[],
    partial_variables={
        "format_instructions": parser.get_format_instructions(),
    },
    template="""Generate the name, age, and city of a fictional person.

{format_instructions}""",
)

chain = template | model | parser
result = chain.invoke({})

print(result)
print(type(result))
print(result["name"])
```

The parser's `get_format_instructions()` method adds JSON-specific instructions to the prompt.

### Example JSON Response

```json
{
  "name": "Aarav",
  "age": 26,
  "city": "Delhi"
}
```

JSON data becomes a Python dictionary. It can be accessed with keys:

```python
name = result["name"]
age = result["age"]
city = result["city"]
```

### JSON Parser Without a Chain

```python
prompt = template.invoke({})
response = model.invoke(prompt)
result = parser.parse(response.content)
```

When no input variables exist, a blank dictionary can be passed to `chain.invoke({})`.

**Use when:** The result should be JSON or a Python dictionary and exact field names do not need to be enforced through a schema.

**Limitation:** JSON output parsing does not reliably enforce a predefined schema. The model decides much of the response structure unless additional prompt instructions reduce ambiguity.

## 6. Structured Output Parser

`StructuredOutputParser` uses response schemas to tell the model which fields to return.

```python
from langchain.output_parsers import (
    StructuredOutputParser,
    ResponseSchema,
)


response_schemas = [
    ResponseSchema(
        name="fact_1",
        description="First fact about the topic",
    ),
    ResponseSchema(
        name="fact_2",
        description="Second fact about the topic",
    ),
    ResponseSchema(
        name="fact_3",
        description="Third fact about the topic",
    ),
]

parser = StructuredOutputParser.from_response_schemas(
    response_schemas
)
```

### Chain Example

```python
from langchain_core.prompts import PromptTemplate


template = PromptTemplate(
    input_variables=["topic"],
    partial_variables={
        "format_instructions": parser.get_format_instructions(),
    },
    template="""Give three facts about {topic}.

{format_instructions}""",
)

chain = template | model | parser

result = chain.invoke({"topic": "Black holes"})
print(result)
```

A response can follow the requested structure:

```json
{
  "fact_1": "Black holes have extremely strong gravity.",
  "fact_2": "Black holes can form after massive stars collapse.",
  "fact_3": "The boundary around a black hole is called the event horizon."
}
```

`ResponseSchema` provides field names and descriptions. The generated format instructions guide the model toward that structure.

**Use when:** The response must include specific field names and a stable shape.

**Limitation:** Structured output parsing does not provide Pydantic-level runtime validation. A field described as an integer can still contain a string unless application code checks it.

## 7. Pydantic Output Parser

`PydanticOutputParser` combines schema enforcement with Pydantic validation. It can check field types and constraints before parsed data reaches the application.

```python
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field


class Person(BaseModel):
    name: str = Field(description="Name of the person")
    age: int = Field(
        ge=18,
        description="Age of the person",
    )
    city: str = Field(description="City of the person")


model = ChatOpenAI(model="gpt-4o")
parser = PydanticOutputParser(pydantic_object=Person)

template = PromptTemplate(
    input_variables=["place"],
    partial_variables={
        "format_instructions": parser.get_format_instructions(),
    },
    template="""Generate the name, age, and city of a fictional {place} person.

{format_instructions}""",
)

chain = template | model | parser

result = chain.invoke({"place": "Indian"})
print(result)
print(type(result))
print(result.name)
print(result.age)
print(result.city)
```

The parser supplies a Pydantic-compatible JSON schema and format instructions to the model. After a response is received, Pydantic validates it.

The `ge=18` constraint means the age must be greater than or equal to 18. An invalid value raises a validation error instead of being silently accepted.

### Pydantic Features

- Required and optional fields
- Default values
- Type hints
- Numeric constraints
- String constraints
- Field descriptions
- Email and regular expression validation
- Conversion to dictionaries or JSON

Use `model_dump()` to convert a Pydantic object to a dictionary.

```python
data = result.model_dump()
```

Use `model_dump_json()` to convert it to JSON.

```python
json_data = result.model_dump_json()
```

**Use when:** The response needs both a stable structure and runtime validation.

## 8. Output Parser Comparison

| Parser | Output | Schema | Validation |
| :--- | :--- | :--- | :--- |
| StringOutputParser | Python string | No | No |
| JsonOutputParser | Python dictionary | No enforced schema | No Pydantic validation |
| StructuredOutputParser | Python dictionary | Response schema | No type validation |
| PydanticOutputParser | Pydantic object | Pydantic model | Pydantic validation |

### Choosing a Parser

| Requirement | Parser |
| :--- | :--- |
| Plain text or summarization | StringOutputParser |
| General JSON with flexible structure | JsonOutputParser |
| Exact field names and response shape | StructuredOutputParser |
| Exact types and field constraints | PydanticOutputParser |

Pydantic output parsing is usually the preferred choice for applications that validate and process model-produced records.

## 9. Chains and Parser Placement

A typical chain places the parser after the model:

```python
chain = prompt_template | model | parser
```

The parser can then be used again in the next stage:

```python
chain = (
    detailed_report_prompt
    | model
    | string_parser
    | summary_prompt
    | model
    | string_parser
)
```

Parser placement depends on the output needed in the next stage:

- Use a string parser before another text prompt.
- Use a JSON, structured, or Pydantic parser before application logic.
- Use a Pydantic parser before database or API integration that requires validated fields.

## 10. Model Compatibility

Output parsers can work with OpenAI, Hugging Face, local open-source models, and other providers if the model generates content through the LangChain message interface.

Providers differ in:

- JSON reliability
- Instruction-following quality
- Native structured-output support
- Function-calling support
- Response format

An output parser improves integration, but it does not guarantee that every model will follow a schema perfectly. Prompt instructions and model capability still matter.

For a model that already supports native structured output, `with_structured_output` can be simpler. Output parsers remain useful when:

- The model lacks native structured output support.
- The application uses a provider-independent workflow.
- Pydantic or schema instructions need to be inserted into the prompt.
- The response is processed in a chain.

## 11. Other LangChain Output Parsers

LangChain also provides specialized parsers, including:

- CSV output parser
- List output parser
- Comma-separated list output parser
- Markdown list output parser
- Numbered list output parser
- XML output parser
- Datetime parser
- Enum output parser
- Fixing parser
- Retry parser

Documentation should be checked for the parser available in the installed LangChain version.

### Fixing and Retry Behavior

Some parser workflows attempt to recover from malformed model responses:

- A fixing parser asks the model to correct an invalid response.
- A retry parser retries parsing with additional context.

These approaches help with malformed output but do not replace validation or application-level error handling.

## 12. Minimal Runnable Example

```python
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field


class Product(BaseModel):
    name: str = Field(description="Product name")
    rating: int = Field(ge=1, le=5)
    summary: str = Field(description="Brief product summary")


model = ChatOpenAI(model="gpt-4o")
parser = PydanticOutputParser(pydantic_object=Product)

prompt = PromptTemplate(
    input_variables=["review"],
    partial_variables={
        "format_instructions": parser.get_format_instructions(),
    },
    template="""Parse this product review:

{review}

{format_instructions}""",
)

chain = prompt | model | parser

result = chain.invoke({
    "review": "The phone is fast and the battery lasts all day.",
})

print(result.name)
print(result.rating)
print(result.summary)
```
