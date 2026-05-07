"""LiteLLM integration primitives for miniagent.

The objects in this module translate between the runtime's minimal message
history format and LiteLLM's completion API. The provider deliberately keeps a
small API surface so the rest of the project can remain focused on the ReAct
loop rather than model-vendor details.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import litellm
from litellm.types.utils import Usage


@dataclass
class LLMResponse:
    """Normalized model response consumed by the runtime layer.

    The runtime only needs a small amount of information from a model call:
    plain-text content, optional tool calls, the selected model identifier, and
    token usage metadata. Storing those fields in a compact dataclass keeps the
    engine independent from LiteLLM's richer but provider-shaped response type.

    Attributes:
        content: Assistant text returned by the model. This is an empty string
            when the model responded exclusively with tool calls.
        tool_calls: Tool call payloads represented as plain dictionaries in the
            same structure expected by LiteLLM-compatible chat histories.
        model: Model identifier reported by the provider for the response.
        usage: Token accounting metadata when the provider returns it.
        finish_reason: Provider-specific completion reason for the first choice.
    """

    content: str = ""
    tool_calls: list[dict[str, Any]] = field(default_factory=list)
    model: str = ""
    usage: Usage | None = None
    finish_reason: str = ""


class LLMProvider:
    """Thin asynchronous wrapper around LiteLLM chat completions.

    The provider owns model configuration and exposes a single ``generate``
    method that accepts the runtime's message history. It hides provider
    configuration details, forwards optional tool schemas, and normalizes the
    raw LiteLLM result into :class:`LLMResponse`.
    """

    def __init__(
        self,
        model: str,
        *,
        api_key: str | None = None,
        api_base: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        top_p: float | None = None,
        stop: list[str] | None = None,
        num_retries: int | None = None,
    ) -> None:
        """Initialize provider configuration for future model calls.

        Args:
            model: Fully qualified LiteLLM model name, such as
                ``"gpt-4o-mini"`` or a provider-prefixed identifier.
            api_key: Explicit API key to pass to LiteLLM. When omitted, the
                underlying provider usually falls back to environment variables.
            api_base: Optional custom base URL for provider-compatible APIs.
            temperature: Sampling temperature forwarded to LiteLLM.
            max_tokens: Maximum number of completion tokens to request.
            top_p: Optional nucleus sampling threshold.
            stop: Optional list of stop sequences.
            num_retries: Optional retry count for transient provider failures.
        """
        self._model = model
        self._api_key = api_key
        self._api_base = api_base
        self._temperature = temperature
        self._max_tokens = max_tokens
        self._top_p = top_p
        self._stop = stop
        self._num_retries = num_retries

    @property
    def model(self) -> str:
        """Return the configured model identifier.

        Returns:
            The LiteLLM model name that will be used for subsequent requests.
        """
        return self._model

    async def generate(
        self,
        messages: list[dict[str, Any]],
        *,
        tools: list[dict[str, Any]] | None = None,
    ) -> LLMResponse:
        """Call LiteLLM and normalize the result.

        Args:
            messages: Conversation history in chat-completion dictionary form.
                Each message is passed through to LiteLLM unchanged.
            tools: Optional tool definitions in the OpenAI-compatible schema
                supported by LiteLLM.

        Returns:
            A normalized :class:`LLMResponse` instance containing only the
            fields needed by the runtime.
        """
        params = self._build_params(tools=tools)
        response = await litellm.acompletion(
            model=self._model,
            messages=messages,
            **params,
        )
        return self._parse_response(response)

    def _build_params(self, *, tools: list[dict[str, Any]] | None) -> dict[str, Any]:
        """Build the keyword arguments passed to LiteLLM.

        Only explicitly configured options are included so that LiteLLM can
        continue to apply its own defaults and provider-specific environment
        resolution.

        Args:
            tools: Optional tool schema definitions to forward to LiteLLM.

        Returns:
            A dictionary of LiteLLM keyword arguments.
        """
        params: dict[str, Any] = {}
        if self._api_key is not None:
            params["api_key"] = self._api_key
        if self._api_base is not None:
            params["api_base"] = self._api_base
        if self._temperature is not None:
            params["temperature"] = self._temperature
        if self._max_tokens is not None:
            params["max_tokens"] = self._max_tokens
        if self._top_p is not None:
            params["top_p"] = self._top_p
        if self._stop is not None:
            params["stop"] = self._stop
        if self._num_retries is not None:
            params["num_retries"] = self._num_retries
        if tools is not None:
            params["tools"] = tools
        return params

    @staticmethod
    def _parse_response(response: Any) -> LLMResponse:
        """Convert a raw LiteLLM response object into ``LLMResponse``.

        Args:
            response: Raw object returned by ``litellm.acompletion``.

        Returns:
            A normalized response object suitable for the runtime layer.
        """
        choice = response.choices[0]
        message = choice.message

        raw_tool_calls: list[dict[str, Any]] = []
        if message.tool_calls:
            raw_tool_calls = [
                {
                    "id": tool_call.id,
                    "type": tool_call.type,
                    "function": {
                        "name": tool_call.function.name,
                        "arguments": tool_call.function.arguments,
                    },
                }
                for tool_call in message.tool_calls
            ]

        return LLMResponse(
            content=message.content or "",
            tool_calls=raw_tool_calls,
            model=response.model,
            usage=response.usage,
            finish_reason=choice.finish_reason or "",
        )
