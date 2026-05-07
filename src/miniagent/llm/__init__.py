"""Language-model integrations used by miniagent.

The subpackage currently provides a single LiteLLM-backed provider wrapper and
the normalized response type returned by that wrapper. The goal is to keep the
integration boundary narrow so the runtime stays decoupled from LiteLLM's raw
response objects.
"""

from .provider import LLMProvider, LLMResponse

__all__ = ["LLMProvider", "LLMResponse"]
