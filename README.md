# miniagent

[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![uv](https://img.shields.io/badge/package%20manager-uv-5C5CFF)](https://docs.astral.sh/uv/)
[![LiteLLM](https://img.shields.io/badge/LLM-LiteLLM-111827)](https://github.com/BerriAI/litellm)
[![Ruff](https://img.shields.io/badge/lint-ruff-D7FF64?logo=ruff&logoColor=black)](https://docs.astral.sh/ruff/)
[![Docs](https://img.shields.io/badge/docs-Sphinx-0A507A)](https://www.sphinx-doc.org/)

[English](README.md) | [简体中文](README.zh-CN.md)

> A minimal ReAct agent for Python, built on top of LiteLLM.

miniagent keeps the moving parts explicit: one provider wrapper, one ReAct
execution loop, and one lightweight tool protocol. It is intended as a clean
starting point for people who want to understand or extend an agent without
first adopting a large framework.

## Contents

- [Why miniagent](#why-miniagent)
- [Highlights](#highlights)
- [Why LiteLLM](#why-litellm)
- [Architecture](#architecture)
- [Quick start](#quick-start)
- [Minimal example](#minimal-example)
- [Project structure](#project-structure)
- [Development workflow](#development-workflow)
- [Public API](#public-api)
- [FAQ](#faq)

## Why miniagent

- Tiny codebase with a clear control flow
- Modern Python packaging with `uv` and a `src/` layout
- Minimal but complete project setup: tests, linting, docs, and lockfile
- Easy to fork and evolve into your own agent runtime

## Highlights

- Python 3.12+
- Async LiteLLM provider wrapper
- Minimal ReAct loop with tool-call handling
- Structural tool protocol for custom tools
- `pytest` test suite
- `ruff` linting
- Minimal Sphinx documentation

## Why LiteLLM

miniagent does not talk to provider SDKs directly. Instead, it uses LiteLLM as
the model integration boundary.

That choice is intentional:

- it keeps the runtime independent from any single model vendor
- it lets the project use one chat-completion interface across multiple providers
- it keeps credential handling aligned with standard provider environment variables
- it avoids turning this repository into a provider-specific example

In practice, LiteLLM is responsible for two things here:

1. accepting a model identifier such as `gpt-4o-mini`
2. forwarding requests to the underlying provider while returning an OpenAI-like response shape

miniagent then wraps that response in `LLMProvider` and normalizes it into
`LLMResponse` so the ReAct runtime can stay focused on reasoning, tool calls,
and control flow.

If you swap providers later, the rest of the runtime usually does not need to
change. In most cases you only update:

- the model name passed into `LLMProvider`
- the corresponding provider credentials in your environment

## Architecture

```mermaid
flowchart TD
    A[User Input] --> B[ReActEngine]
    B --> C[LLMProvider]
    B --> D[Tools]
    C --> B
    D --> B
    B --> E[AgentResponse]
```

The core loop lives in `ReActEngine`: build messages, call the model, execute
tools if requested, append observations, and stop when the model returns a
final answer.

## Quick start

### 1. Install dependencies

```bash
uv sync --dev
```

### 2. Configure model credentials

LiteLLM reads the usual provider-specific environment variables. For example:

```bash
export OPENAI_API_KEY="your-api-key"
```

That means miniagent itself does not define a custom credential system. It
leans on LiteLLM's existing provider conventions so the project remains easy to
adapt to OpenAI-compatible, Anthropic, OpenRouter, and other supported backends.

### 3. Run the test suite

```bash
uv run pytest
```

### 4. Build the documentation

```bash
uv run sphinx-build -b html docs docs/_build/html
```

## Minimal example

```python
import asyncio

from miniagent import LLMProvider, ReActEngine


async def main() -> None:
    provider = LLMProvider(model="gpt-4o-mini")
    agent = ReActEngine(
        provider,
        system_prompt="You are a concise assistant.",
    )

    result = await agent.run("Explain the ReAct pattern in one sentence.")
    print(result.content)


asyncio.run(main())
```

## Project structure

```text
miniagent
├── docs/               # Sphinx documentation
├── src/
│   └── miniagent/      # Package source
├── tests/              # Pytest suite
├── pyproject.toml      # Project metadata and tool configuration
├── uv.lock             # Locked dependency graph
├── README.md           # English overview
└── README.zh-CN.md     # Chinese overview
```

## Development workflow

```bash
uv run pytest
uv run ruff check .
uv run ruff format .
uv run sphinx-build -b html docs docs/_build/html
```

## Public API

The package currently exports:

- `LLMProvider`
- `LLMResponse`
- `ReActEngine`
- `AgentResponse`

## FAQ

### Is this a full agent framework?

No. The goal is the opposite: keep the implementation small and explicit so
you can layer your own abstractions on top of it.

### Where do I add custom tools?

Implement the structural tool protocol and pass tool instances into
`ReActEngine(..., tools=[...])`.

### Why LiteLLM?

It gives the project one thin integration surface for multiple model
providers without adding framework-heavy abstractions to the runtime.

It also lets the project stay focused on the ReAct loop itself instead of
teaching a different SDK pattern for every provider.

### Where are the docs generated?

The HTML build output is written to `docs/_build/html`.

## Design goal

This repository is not trying to hide agent behavior behind a large runtime.
It is meant to stay small enough that you can read the full control path in a
single sitting and then evolve it in your own direction.
