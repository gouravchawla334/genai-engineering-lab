# GenAI Engineering Lab

> Hands-on LangChain and LangGraph engineering lab: runnable examples, technical notes and end-to-end agentic AI projects, organized as a permanent reference.

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![LangChain](https://img.shields.io/badge/LangChain-enabled-green)
![LangGraph](https://img.shields.io/badge/LangGraph-enabled-green)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

## What this repository is
A single place for everything I build while working with LLM orchestration frameworks:

- **`learning/`**: topic-wise, runnable examples with short notes next to the code
- **`projects/`**: self-contained applications with their own README and architecture notes
- **`docs/`**: cross-cutting architecture decisions and references
- **`lab_utils/`**: shared helpers (config loading, model factory) so every example stays small

## Tech stack
Python 3.10+, LangChain, LangGraph, Pydantic, Google Gemini (default) with OpenAI/Anthropic switchable through environment variables.

## Repository structure
```text
genai-engineering-lab/
├── learning/
│   ├── langchain/        fundamentals, parsers, LCEL, RAG components, tools, memory
│   ├── langgraph/        state graphs, workflows, persistence, HITL, agents, multi-agent
│   ├── rag_patterns/     basic, advanced and agentic RAG
│   └── mcp/              Model Context Protocol servers and clients
├── projects/             end-to-end applications
├── lab_utils/            shared config and model factory
├── data/                 small sample documents for experiments
├── docs/                 architecture notes and references
├── tests/                smoke tests
└── assets/diagrams/      diagrams used in documentation
```

## Topic index

### LangChain
| Topic | Folder |
|-------|--------|
| Models and prompts | [`learning/langchain/01_fundamentals`](learning/langchain/01_fundamentals) |
| Structured output and parsers | [`learning/langchain/02_structured_output_parsers`](learning/langchain/02_structured_output_parsers) |
| Chains and LCEL | [`learning/langchain/03_chains_lcel`](learning/langchain/03_chains_lcel) |
| RAG components | [`learning/langchain/04_rag_components`](learning/langchain/04_rag_components) |
| Tools and agents | [`learning/langchain/05_tools_and_agents`](learning/langchain/05_tools_and_agents) |
| Memory | [`learning/langchain/06_memory`](learning/langchain/06_memory) |

### LangGraph
| Topic | Folder |
|-------|--------|
| State, nodes and edges | [`learning/langgraph/01_fundamentals`](learning/langgraph/01_fundamentals) |
| Workflows and routing | [`learning/langgraph/02_workflows`](learning/langgraph/02_workflows) |
| Persistence and memory | [`learning/langgraph/03_persistence_memory`](learning/langgraph/03_persistence_memory) |
| Streaming and observability | [`learning/langgraph/04_streaming_observability`](learning/langgraph/04_streaming_observability) |
| Human in the loop | [`learning/langgraph/05_human_in_the_loop`](learning/langgraph/05_human_in_the_loop) |
| Agents and tools | [`learning/langgraph/06_agents_and_tools`](learning/langgraph/06_agents_and_tools) |
| Multi-agent systems | [`learning/langgraph/07_multi_agent`](learning/langgraph/07_multi_agent) |

### Other
| Topic | Folder |
|-------|--------|
| RAG patterns | [`learning/rag_patterns`](learning/rag_patterns) |
| MCP | [`learning/mcp`](learning/mcp) |

## Featured projects
| Project | Description | Status |
|---------|-------------|--------|
| [Document Assistant](projects/document_assistant) | RAG-based Q&A over private documents | Planned |
| [Research Agent](projects/research_agent) | LangGraph agent that plans, searches and summarizes | Planned |
| [Data Engineering Agent](projects/data_engineering_agent) | Agent that assists with data pipeline tasks on GCP | Planned |

## Getting started
```bash
git clone https://github.com/gouravchawla334/genai-engineering-lab.git
cd genai-engineering-lab

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -r requirements.txt
pip install -e .                   # makes `lab_utils` importable everywhere

cp .env.example .env               # then add your API key(s)
python learning/langgraph/01_fundamentals/hello_graph.py
```

## Conventions
- One topic = one numbered folder under `learning/<framework>/`, with a `README.md` describing the concept, the files and the gotchas.
- Python files use descriptive `snake_case` names, for example `conditional_routing.py`.
- Every runnable file has a `main()` and an `if __name__ == "__main__"` guard.
- Secrets live only in `.env` (never committed). `.env.example` documents the variables.
- Dependencies are pinned once an example set is stable (`pip freeze`), since these libraries evolve quickly.

## Roadmap
- [ ] Complete the LangChain topic set
- [ ] Complete the LangGraph topic set
- [ ] Ship the first end-to-end project
- [ ] Add evaluation and observability examples

## References
See [`docs/references`](docs/references) for learning resources and official documentation links.

## License
MIT. See [LICENSE](LICENSE).
