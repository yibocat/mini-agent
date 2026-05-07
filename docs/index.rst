miniagent
=========

miniagent is a minimal ReAct agent packaged with a modern Python project
layout. The goal is to keep the runtime small and readable while still being
ready for local development, testing, and publication.

The project is intentionally narrow in scope. It focuses on the smallest set
of abstractions required to run a ReAct-style agent:

- a provider wrapper around LiteLLM
- a runtime loop that performs reason, act, and observe iterations
- a structural protocol for registering tools

That makes the codebase suitable for two common use cases:

- understanding how a minimal tool-using agent works without a large framework
- using the repository as a clean starting point for a more customized runtime

What you will find in this documentation:

- how to install and run the project locally
- how the runtime is structured internally
- how to work on the project as a normal Python package
- where to look for the public API and extension points

.. toctree::
   :maxdepth: 2
   :caption: Contents

   usage
   architecture
   development
   api

Overview
--------

miniagent keeps the control path short enough that you can read the important
parts in one sitting. A typical run looks like this:

1. A caller creates an :class:`miniagent.llm.provider.LLMProvider`.
2. The caller passes that provider into :class:`miniagent.runtime.engine.ReActEngine`.
3. The engine sends the current message history to the model.
4. If the model requests tool calls, the engine executes them and appends the results.
5. When the model returns a final answer, the engine returns an :class:`miniagent.runtime.types.AgentResponse`.

Package layout
--------------

The source code is organized into three subpackages:

``miniagent.llm``
   Model-provider integration and response normalization.

``miniagent.runtime``
   The core ReAct loop, per-run state container, and response object.

``miniagent.tools``
   The protocol that tool implementations must satisfy.

If you are new to the project, start with :doc:`usage`, then read
:doc:`architecture` before diving into the :doc:`api` reference.
