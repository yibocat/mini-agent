"""Tool-layer exports for miniagent.

The tools package defines the protocol that tool implementations must satisfy.
Keeping the public surface small makes it easy to register plain Python
objects as tools without depending on a heavyweight framework abstraction.
"""

from .protocols import Tool

__all__ = ["Tool"]
