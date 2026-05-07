"""Core runtime implementation for the minimal ReAct loop.

The engine coordinates three responsibilities: constructing the evolving chat
history, invoking the language model through the provider wrapper, and routing
tool calls back into the conversation until a final assistant answer is
produced.
"""

from __future__ import annotations

import json
import logging
from typing import Any

from litellm.types.utils import Usage

from ..llm.provider import LLMProvider
from ..tools.protocols import Tool
from .context import AgentContext
from .types import AgentResponse

logger = logging.getLogger(__name__)


class ReActEngine:
    """Execute a minimal ReAct reasoning loop.

    A run starts with an optional system prompt and a user message. On each
    iteration, the engine asks the model for the next action. If the model
    requests tool calls, the engine executes them, appends their outputs to the
    message history, and continues. If the model returns plain content instead,
    that content is treated as the final answer.
    """

    def __init__(
        self,
        provider: LLMProvider,
        *,
        tools: list[Tool] | None = None,
        system_prompt: str = "",
        max_iterations: int = 10,
    ) -> None:
        """Initialize the engine.

        Args:
            provider: Language-model provider used to generate assistant turns.
            tools: Optional collection of tools exposed to the model.
            system_prompt: Optional instruction prepended to every run.
            max_iterations: Hard limit on the number of model turns before the
                engine aborts to avoid infinite loops.
        """
        self._provider = provider
        self._system_prompt = system_prompt
        self._max_iterations = max_iterations
        self._tools: dict[str, Tool] = {tool.name: tool for tool in (tools or [])}

    async def run(self, user_message: str) -> AgentResponse:
        """Run the ReAct loop until a final answer is produced.

        Args:
            user_message: Input prompt or instruction supplied by the caller.

        Returns:
            An :class:`AgentResponse` containing the final assistant content,
            number of iterations used, and cumulative token accounting.

        Raises:
            RuntimeError: If the engine reaches ``max_iterations`` without
                receiving a final assistant answer.
        """
        context = AgentContext()
        context.messages = self._build_initial_messages(user_message)

        for iteration in range(1, self._max_iterations + 1):
            context.iteration = iteration

            response = await self._provider.generate(
                context.messages,
                tools=self._tool_schemas() or None,
            )
            _accumulate_usage(context, response)

            if response.tool_calls:
                context.messages.append(
                    {
                        "role": "assistant",
                        "content": response.content or None,
                        "tool_calls": response.tool_calls,
                    }
                )
                for tool_call in response.tool_calls:
                    result = await self._execute_tool(tool_call)
                    context.messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": result["tool_call_id"],
                            "content": result["content"],
                        }
                    )
                continue

            return AgentResponse(
                content=response.content,
                iterations=iteration,
                usage=context.total_usage,
            )

        raise RuntimeError(
            f"ReAct loop reached max_iterations ({self._max_iterations}) without a final answer"
        )

    def _build_initial_messages(self, user_message: str) -> list[dict[str, str]]:
        """Construct the initial message history for a run.

        Args:
            user_message: Input provided by the caller.

        Returns:
            A message list containing the optional system prompt followed by the
            user message.
        """
        messages: list[dict[str, str]] = []
        if self._system_prompt:
            messages.append({"role": "system", "content": self._system_prompt})
        messages.append({"role": "user", "content": user_message})
        return messages

    def _tool_schemas(self) -> list[dict[str, Any]]:
        """Build LiteLLM-compatible tool schemas from registered tools.

        Returns:
            A list of OpenAI-compatible function tool definitions derived from
            the registered tool objects.
        """
        return [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.parameters,
                },
            }
            for tool in self._tools.values()
        ]

    async def _execute_tool(self, tool_call: dict[str, Any]) -> dict[str, str]:
        """Execute a single tool call requested by the model.

        The engine performs defensive handling here so that missing tools,
        malformed JSON arguments, and runtime failures are all turned back into
        tool messages the model can observe on the next iteration.

        Args:
            tool_call: Tool invocation payload returned by the model.

        Returns:
            A dictionary containing the tool call identifier and textual tool
            output suitable for appending to the message history.
        """
        name = tool_call["function"]["name"]
        tool = self._tools.get(name)
        if tool is None:
            return {
                "tool_call_id": tool_call["id"],
                "content": f"Tool '{name}' not found",
            }

        try:
            arguments = json.loads(tool_call["function"]["arguments"])
        except (json.JSONDecodeError, KeyError):
            raw_arguments = tool_call.get("function", {}).get("arguments", "")
            return {
                "tool_call_id": tool_call["id"],
                "content": f"Invalid tool arguments: {raw_arguments}",
            }

        try:
            return await tool.execute(tool_call_id=tool_call["id"], arguments=arguments)
        except Exception as exc:  # pragma: no cover - defensive fallback
            logger.debug("Tool '%s' raised: %s", name, exc)
            return {"tool_call_id": tool_call["id"], "content": str(exc)}


def _accumulate_usage(context: AgentContext, response: Any) -> None:
    """Aggregate token usage from a model response into the run context.

    Args:
        context: Mutable runtime state for the current run.
        response: Normalized model response or a response-like object exposing a
            ``usage`` attribute.
    """
    if response.usage is None:
        return
    if context.total_usage is None:
        context.total_usage = response.usage
        return

    context.total_usage = Usage(
        prompt_tokens=context.total_usage.prompt_tokens + response.usage.prompt_tokens,
        completion_tokens=context.total_usage.completion_tokens + response.usage.completion_tokens,
        total_tokens=context.total_usage.total_tokens + response.usage.total_tokens,
    )
