from __future__ import annotations

from types import SimpleNamespace

from litellm.types.utils import Usage

from miniagent.llm.provider import LLMProvider


def test_build_params_only_includes_explicit_values() -> None:
    provider = LLMProvider(
        model="gpt-4o-mini",
        api_key="secret",
        temperature=0.2,
        max_tokens=256,
    )

    params = provider._build_params(tools=[{"type": "function", "function": {"name": "echo"}}])

    assert params == {
        "api_key": "secret",
        "temperature": 0.2,
        "max_tokens": 256,
        "tools": [{"type": "function", "function": {"name": "echo"}}],
    }


def test_parse_response_normalises_content_and_tool_calls() -> None:
    raw_response = SimpleNamespace(
        model="gpt-4o-mini",
        usage=Usage(prompt_tokens=5, completion_tokens=3, total_tokens=8),
        choices=[
            SimpleNamespace(
                finish_reason="tool_calls",
                message=SimpleNamespace(
                    content=None,
                    tool_calls=[
                        SimpleNamespace(
                            id="call_1",
                            type="function",
                            function=SimpleNamespace(
                                name="echo",
                                arguments='{"text": "hello"}',
                            ),
                        )
                    ],
                ),
            )
        ],
    )

    parsed = LLMProvider._parse_response(raw_response)

    assert parsed.content == ""
    assert parsed.model == "gpt-4o-mini"
    assert parsed.finish_reason == "tool_calls"
    assert parsed.tool_calls == [
        {
            "id": "call_1",
            "type": "function",
            "function": {
                "name": "echo",
                "arguments": '{"text": "hello"}',
            },
        }
    ]
