Architecture
============

This page explains the internal structure of miniagent and how a single run
flows through the system.

Design principles
-----------------

The project is intentionally small, but the structure is still deliberate.

- The model-provider boundary is separated from runtime logic.
- The ReAct loop is explicit rather than framework-driven.
- Tools use a structural protocol, so regular Python objects can participate.
- The final caller-facing result is small and stable.

Core modules
------------

``miniagent.llm.provider``
   Defines :class:`miniagent.llm.provider.LLMProvider` and
   :class:`miniagent.llm.provider.LLMResponse`. This layer calls LiteLLM and
   normalizes raw provider responses into the smaller shape used by the runtime.

``miniagent.runtime.context``
   Defines :class:`miniagent.runtime.context.AgentContext`, the mutable state
   container used during a single run.

``miniagent.runtime.engine``
   Defines :class:`miniagent.runtime.engine.ReActEngine`, which orchestrates
   model calls, tool execution, and termination behavior.

``miniagent.runtime.types``
   Defines :class:`miniagent.runtime.types.AgentResponse`, the final value
   returned to callers after a run completes.

``miniagent.tools.protocols``
   Defines :class:`miniagent.tools.protocols.Tool`, the protocol tool objects
   must satisfy.

Execution flow
--------------

At a high level, one run follows this sequence:

1. The caller constructs a provider and an engine.
2. The engine creates the initial message list.
3. The engine sends those messages to the provider.
4. The provider calls LiteLLM and returns an ``LLMResponse``.
5. If the response contains tool calls, the engine executes them one by one.
6. Tool results are appended to the message history.
7. The engine repeats the loop until a final answer is returned.
8. The engine produces an ``AgentResponse`` with final content and usage data.

The main benefit of this design is that each step is directly visible in code.
There is no hidden planner, no background state machine, and no implicit tool
registry.

Message lifecycle
-----------------

miniagent uses a chat-history structure compatible with OpenAI-style message
payloads.

The initial history looks like this:

.. code-block:: text

   [
     {"role": "system", "content": "..."},
     {"role": "user", "content": "..."}
   ]

If the model requests tools, the engine appends an assistant message with the
tool-call payload and then adds one tool message for each executed tool. That
updated history is sent back to the model on the next iteration.

Tool execution model
--------------------

Tool execution is intentionally conservative.

- Tools are looked up by name from the registry passed into the engine.
- Tool arguments are parsed from JSON.
- Missing tools and runtime failures are turned into textual observations.

This keeps the loop simple and gives the model a chance to react to failures on
the next iteration instead of terminating the run immediately.

Termination behavior
--------------------

The loop ends in one of two ways:

- The model returns assistant content with no tool calls.
- The engine reaches ``max_iterations`` and raises ``RuntimeError``.

The second path is a safety mechanism. In a larger system you might add more
structured retry, tracing, or timeout behavior, but for a minimal agent this
explicit cap is enough.

Extension points
----------------

The most natural ways to extend the project are:

- add more tools
- wrap configuration around ``LLMProvider`` construction
- add tracing or logging around the engine loop
- extend the response and context types if you need richer run metadata

The codebase is small enough that these changes can remain local instead of
forcing a broad framework migration.
