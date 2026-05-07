Development
===========

This page documents the local workflow for maintaining miniagent as a normal
Python project.

Environment setup
-----------------

The project targets Python 3.12 and above and uses ``uv`` for dependency and
environment management.

Create or refresh the local environment with:

.. code-block:: bash

   uv sync --dev

This installs both runtime and development dependencies using the lock file
committed to the repository.

Repository workflow
-------------------

The repository is organized to be publishable and CI-friendly.

- Source code lives under ``src/miniagent``.
- Tests live under ``tests``.
- Documentation lives under ``docs``.
- Project metadata and tool configuration live in ``pyproject.toml``.

Because the package uses the ``src`` layout, imports in tests and docs resolve
against the installed package rather than accidentally importing from the
repository root.

Local checks
------------

The main checks you should run before pushing changes are:

Linting:

.. code-block:: bash

   uv run ruff check .

Formatting verification:

.. code-block:: bash

   uv run ruff format --check .

Tests:

.. code-block:: bash

   uv run pytest

Documentation build:

.. code-block:: bash

   uv run sphinx-build -W -b html docs docs/_build/html

Package build:

.. code-block:: bash

   uv build

CI expectations
---------------

The GitHub Actions workflow in ``.github/workflows/ci.yml`` runs the same
quality gates automatically:

- test matrix on supported Python versions
- Ruff linting
- Ruff formatting checks
- package build
- Sphinx documentation build

The documentation and distribution outputs are uploaded as workflow artifacts,
which makes CI useful not only for pass/fail checks but also for inspecting the
generated results.

Git hooks
---------

The repository also includes a ``pre-commit`` configuration for local Git hook
enforcement.

- The ``pre-commit`` stage runs fast checks such as whitespace cleanup, YAML and
   TOML validation, and Ruff-based code checks.
- The ``pre-push`` stage runs the same full validation suite used for local
   pre-push verification before code is pushed upstream.

Install both hook stages with:

.. code-block:: bash

   uv run pre-commit install --install-hooks --hook-type pre-commit --hook-type pre-push

Documentation workflow
----------------------

The Sphinx configuration is intentionally simple.

- ``docs/index.rst`` is the documentation entry point.
- ``docs/api.rst`` is generated from source docstrings through autodoc.
- ``sphinx.ext.napoleon`` is enabled so Google-style docstrings render cleanly.

If you expand the source code, keep the narrative pages and API reference in
sync. Narrative pages should explain intent and workflow, while the API
reference should stay close to the source.

When to change what
-------------------

Use the narrative docs when you need to explain:

- architecture
- development workflow
- project conventions
- common extension patterns

Use source docstrings when you need to explain:

- class responsibilities
- method arguments and return values
- invariants or failure modes
- integration behavior at a specific code boundary

That split keeps the docs useful instead of duplicating the same information in
two different places.
