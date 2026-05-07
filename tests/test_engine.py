from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from litellm.types.utils import Usage

from miniagent.llm.provider import LLMResponse
from miniagent.runtime.engine import ReActEngine


@dataclass
class FakeProvider:
    responses: list[LLMResponse]

    def __post_init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    async def generate(
        self,
        messages: list[dict[str, Any]],
        *,
        tools: list[dict[str, Any]] | None = None,
    ) -> LLMResponse:
        self.calls.append({"messages": messages, "tools": tools})
        return self.responses.pop(0)


class EchoTool:
    name = "echo"
    description = "Echo back the user input."
    parameters = {
        "type": "object",
        "properties": {"text": {"type": "string"}},
        "required": ["text"],
    }

    async def execute(self, *, tool_call_id: str, arguments: dict[str, Any]) -> dict[str, str]:
        return {"tool_call_id": tool_call_id, "content": arguments["text"]}


def _usage(prompt_tokens: int, completion_tokens: int) -> Usage:
    return Usage(
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        total_tokens=prompt_tokens + completion_tokens,
    )


async def test_engine_returns_final_response_without_tool_calls() -> None:
    provider = FakeProvider(
        responses=[
            LLMResponse(
                content="ReAct alternates reasoning with tool use.",
                usage=_usage(prompt_tokens=8, completion_tokens=5),
            )
        ]
    )
    engine = ReActEngine(provider=provider, system_prompt="Be concise.")

    result = await engine.run("What is ReAct?")

    assert result.content == "ReAct alternates reasoning with tool use."
    assert result.iterations == 1
    assert result.usage is not None
    assert result.usage.total_tokens == 13
    assert provider.calls[0]["messages"] == [
        {"role": "system", "content": "Be concise."},
        {"role": "user", "content": "What is ReAct?"},
    ]


async def test_engine_executes_tool_calls_and_accumulates_usage() -> None:
    provider = FakeProvider(
        responses=[
            LLMResponse(
                content="",
                tool_calls=[
                    {
                        "id": "call_1",
                        "type": "function",
                        "function": {"name": "echo", "arguments": '{"text": "tool output"}'},
                    }
                ],
                usage=_usage(prompt_tokens=10, completion_tokens=2),
            ),
            LLMResponse(
                content="Final answer after tool use.",
                usage=_usage(prompt_tokens=7, completion_tokens=3),
            ),
        ]
    )
    engine = ReActEngine(provider=provider, tools=[EchoTool()])

    result = await engine.run("Use the echo tool.")

    assert result.content == "Final answer after tool use."
    assert result.iterations == 2
    assert result.usage is not None
    assert result.usage.prompt_tokens == 17
    assert result.usage.completion_tokens == 5
    assert provider.calls[0]["tools"] == [
        {
            "type": "function",
            "function": {
                "name": "echo",
                "description": "Echo back the user input.",
                "parameters": {
                    "type": "object",
                    "properties": {"text": {"type": "string"}},
                    "required": ["text"],
                },
            },
        }
    ]
    assert provider.calls[1]["messages"][-1] == {
        "role": "tool",
        "tool_call_id": "call_1",
        "content": "tool output",
    }
