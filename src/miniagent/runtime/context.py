"""Mutable execution context used during a single agent run.

The context groups together message history, iteration count, and cumulative
token usage so the runtime can evolve state across repeated model and tool
invocations without exposing that mutability to callers.
"""

from __future__ import annotations

from litellm.types.utils import Usage


class AgentContext:
    """Hold mutable state for one invocation of the ReAct engine.

    Attributes:
        messages: Chat history sent to the language model, including user,
            assistant, system, and tool messages.
        iteration: One-based counter representing the current ReAct step.
        total_usage: Aggregated token usage over all model calls performed in a
            single run.
    """

    def __init__(self) -> None:
        """Initialize an empty per-run context."""
        self.messages: list[dict] = []
        self.iteration: int = 0
        self.total_usage: Usage | None = None
