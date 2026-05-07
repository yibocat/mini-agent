# miniagent

[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![uv](https://img.shields.io/badge/package%20manager-uv-5C5CFF)](https://docs.astral.sh/uv/)
[![LiteLLM](https://img.shields.io/badge/LLM-LiteLLM-111827)](https://github.com/BerriAI/litellm)
[![Ruff](https://img.shields.io/badge/lint-ruff-D7FF64?logo=ruff&logoColor=black)](https://docs.astral.sh/ruff/)
[![Docs](https://img.shields.io/badge/docs-Sphinx-0A507A)](https://www.sphinx-doc.org/)

[English](README.md) | [简体中文](README.zh-CN.md)

> 一个基于 LiteLLM 的极简 ReAct Agent Python 项目。

miniagent 刻意保持小而清晰：一个 provider 封装、一个 ReAct 执行循环、一个轻量级工具协议。
它不是“大而全”的 Agent 框架，而是一个便于阅读、便于修改、便于继续往上搭建的基础骨架。

## 目录

- [为什么是 miniagent](#为什么是-miniagent)
- [项目亮点](#项目亮点)
- [架构概览](#架构概览)
- [快速开始](#快速开始)
- [最小示例](#最小示例)
- [项目结构](#项目结构)
- [开发流程](#开发流程)
- [公开 API](#公开-api)
- [常见问题](#常见问题)

## 为什么是 miniagent

- 代码量小，控制路径清晰
- 采用现代 Python 项目组织方式：`uv`、`src/`、锁文件
- 基础设施完整：测试、lint、文档、Git 仓库结构都已就绪
- 适合作为你自己的 Agent Runtime 起点，而不是把设计锁死在框架里

## 项目亮点

- Python 3.12+
- 基于 LiteLLM 的异步 provider 封装
- 支持工具调用的最小 ReAct 循环
- 使用结构化协议定义工具接口，方便扩展
- `pytest` 测试套件
- `ruff` 代码检查
- 最小 Sphinx 文档系统

## 架构概览

```mermaid
flowchart TD
    A[用户输入] --> B[ReActEngine]
    B --> C[LLMProvider]
    B --> D[Tools]
    C --> B
    D --> B
    B --> E[AgentResponse]
```

核心循环就在 `ReActEngine` 中：构造消息、调用模型、执行工具、把观察结果回写到消息历史，直到模型返回最终答案。

## 快速开始

### 1. 安装依赖

```bash
uv sync --dev
```

### 2. 配置模型凭据

LiteLLM 会读取各家 provider 约定的环境变量。例如：

```bash
export OPENAI_API_KEY="your-api-key"
```

### 3. 运行测试

```bash
uv run pytest
```

### 4. 构建文档

```bash
uv run sphinx-build -b html docs docs/_build/html
```

## 最小示例

```python
import asyncio

from miniagent import LLMProvider, ReActEngine


async def main() -> None:
    provider = LLMProvider(model="gpt-4o-mini")
    agent = ReActEngine(
        provider,
        system_prompt="You are a concise assistant.",
    )

    result = await agent.run("请用一句话解释 ReAct 模式。")
    print(result.content)


asyncio.run(main())
```

## 项目结构

```text
miniagent
├── docs/               # Sphinx 文档
├── src/
│   └── miniagent/      # 包源码
├── tests/              # Pytest 测试
├── pyproject.toml      # 项目元数据与工具配置
├── uv.lock             # 依赖锁文件
├── README.md           # 英文说明
└── README.zh-CN.md     # 中文说明
```

## 开发流程

```bash
uv run pytest
uv run ruff check .
uv run ruff format .
uv run sphinx-build -b html docs docs/_build/html
```

## 公开 API

当前包默认导出：

- `LLMProvider`
- `LLMResponse`
- `ReActEngine`
- `AgentResponse`

## 常见问题

### 这是一个完整的 Agent 框架吗？

不是。这个项目的目标恰恰是保持极简，让你可以清楚理解行为控制路径，再决定往上加什么。

### 我应该在哪里添加自定义工具？

实现工具协议，然后通过 `ReActEngine(..., tools=[...])` 传入即可。

### 为什么选 LiteLLM？

因为它可以把多 provider 的模型调用收敛到一个较薄的接口层里，而不会让整个运行时被框架抽象淹没。

### 文档会输出到哪里？

HTML 构建输出目录是 `docs/_build/html`。

## 设计目标

这个仓库不是为了“隐藏复杂性”，而是为了把复杂性暴露在足够小、足够直接的代码里。你可以在一个晚上读完核心路径，然后按自己的方式继续演化它。
