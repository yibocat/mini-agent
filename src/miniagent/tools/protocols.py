"""Protocols that describe the tool contract expected by the runtime.

Tool implementations can be regular Python objects as long as they expose the
attributes and coroutine method described by :class:`Tool`. This keeps the
runtime flexible while still documenting the expected shape precisely.
"""

from __future__ import annotations

from typing import Any, Protocol


class Tool(Protocol):
    """Structural protocol for tools used by the ReAct loop.

    Implementations are identified by name, described in plain text for the
    model, and expose a JSON schema that defines their accepted arguments.
    During execution the engine calls :meth:`execute` with parsed arguments and
    expects a textual observation payload in return.

    Attributes:
        name: Stable tool name exposed to the model.
        description: Human-readable explanation of what the tool does.
        parameters: JSON schema describing the accepted argument structure.
    """

    name: str
    description: str
    parameters: dict[str, Any]

    async def execute(self, *, tool_call_id: str, arguments: dict[str, Any]) -> dict[str, str]:
        """Execute the tool and return a tool-message payload.

        Args:
            tool_call_id: Identifier assigned by the model for this tool call.
            arguments: Parsed JSON arguments supplied by the model.

        Returns:
            A dictionary containing ``tool_call_id`` and string ``content``
            fields suitable for appending as a tool message in the chat history.
        """
        ...
