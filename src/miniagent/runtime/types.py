"""Typed values returned by the runtime layer.

The runtime package intentionally exposes a small result object instead of the
full mutable execution context so callers can depend on a stable, read-only
summary of a completed run.
"""

from __future__ import annotations

from dataclasses import dataclass

from litellm.types.utils import Usage


@dataclass
class AgentResponse:
    """Final result returned by :meth:`miniagent.runtime.engine.ReActEngine.run`.

    Attributes:
        content: Final assistant text produced by the ReAct loop.
        iterations: Number of model turns consumed before completion.
        usage: Aggregated token usage across all model calls in the run, if the
            provider returned usage metadata.
    """

    content: str
    iterations: int
    usage: Usage | None = None
