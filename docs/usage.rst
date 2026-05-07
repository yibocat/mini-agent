Usage
=====

This guide covers the minimum setup required to run miniagent locally.
All commands assume you are working from the repository root.

Installation
------------

Install the project together with development dependencies:

.. code-block:: bash

   uv sync --dev

This creates a local virtual environment and installs the package according to
the committed lock file.

Provider credentials
--------------------

miniagent delegates model calls to LiteLLM, so authentication is configured
through the environment variables expected by the provider you want to use.

LiteLLM is the project's provider abstraction layer. Instead of teaching one
SDK per model vendor, miniagent relies on LiteLLM to provide a single request
surface and a mostly OpenAI-compatible response shape. That is why the runtime
only needs a thin ``LLMProvider`` wrapper instead of multiple provider-specific
integration paths.

For an OpenAI-compatible model, for example:

.. code-block:: bash

   export OPENAI_API_KEY="your-api-key"

If you use another provider, follow LiteLLM's corresponding environment
variable conventions and pass the appropriate model identifier into
``LLMProvider``.

In other words, switching providers usually means changing configuration rather
than rewriting the runtime. The main moving pieces are:

- the model name passed into ``LLMProvider``
- the provider credentials available in the environment
- an optional API base URL when working with compatible proxy or gateway endpoints

Minimal run
-----------

The smallest useful example wires together a provider and the ReAct engine:

.. code-block:: python

   import asyncio

   from miniagent import LLMProvider, ReActEngine


   async def main() -> None:
       provider = LLMProvider(model="gpt-4o-mini")
       agent = ReActEngine(provider, system_prompt="You are concise.")
       result = await agent.run("Explain ReAct in one sentence.")
       print(result.content)


   asyncio.run(main())

The engine handles the loop for you:

1. It builds the initial message history.
2. It sends the current history to the language model.
3. It executes any requested tool calls.
4. It continues until the model returns a final answer.

Using tools
-----------

Tools are regular Python objects that satisfy the structural protocol defined
in ``miniagent.tools.protocols.Tool``. Each tool must expose:

- a ``name`` used by the model
- a ``description`` that explains the tool's behavior
- a JSON-schema ``parameters`` definition
- an async ``execute`` method

Example:

.. code-block:: python

   class EchoTool:
       name = "echo"
       description = "Return the input text unchanged."
       parameters = {
           "type": "object",
           "properties": {
               "text": {"type": "string"},
           },
           "required": ["text"],
       }

       async def execute(self, *, tool_call_id: str, arguments: dict[str, object]) -> dict[str, str]:
           return {
               "tool_call_id": tool_call_id,
               "content": str(arguments["text"]),
           }

Register tools when creating the engine:

.. code-block:: python

   agent = ReActEngine(provider, tools=[EchoTool()])

Runtime behavior
----------------

The runtime deliberately keeps behavior explicit:

- Missing tools are converted into tool-result messages instead of crashing the run.
- Invalid tool-call JSON is returned as a tool observation.
- Token usage is accumulated across model calls when the provider returns usage metadata.
- A hard ``max_iterations`` limit prevents unbounded loops.

Quality checks
--------------

Run the test suite:

.. code-block:: bash

   uv run pytest

Run linting and formatting checks:

.. code-block:: bash

   uv run ruff check .
   uv run ruff format --check .

Build the documentation:

.. code-block:: bash

   uv run sphinx-build -b html docs docs/_build/html

Build the package artifacts:

.. code-block:: bash

   uv build

Where to go next
----------------

After you can run the minimal example successfully, the next useful pages are:

- :doc:`architecture` for the internal control flow
- :doc:`development` for the project workflow and CI expectations
- :doc:`api` for the source-level reference
