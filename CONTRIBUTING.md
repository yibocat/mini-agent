# Contributing

Thanks for considering a contribution to miniagent.

This repository aims to stay small, explicit, and easy to reason about. The
best contributions preserve that design goal instead of adding framework-like
indirection too early.

## Local setup

1. Clone the repository.
2. Create the development environment:

   ```bash
   uv sync --dev
   ```

3. Run the main checks before opening a pull request:

   ```bash
   uv run ruff check .
   uv run ruff format --check .
   uv run pytest
   uv run sphinx-build -W -b html docs docs/_build/html
   ```

If you use pre-commit locally, install the hooks with:

```bash
uv run pre-commit install --install-hooks --hook-type pre-commit --hook-type pre-push
```

This installs both a `pre-commit` hook for fast repository hygiene checks and a
`pre-push` hook that runs the full local validation suite before you push.

## Contribution guidelines

- Keep the implementation minimal and readable.
- Prefer small, focused pull requests over broad refactors.
- Preserve the separation between provider logic, runtime logic, and tool contracts.
- Add or update tests when behavior changes.
- Update docs and docstrings when public behavior or developer workflow changes.

## Style expectations

- Python code should follow the existing Ruff configuration.
- Public and non-trivial internal APIs should have clear English docstrings.
- Documentation should explain both usage and intent, not just repeat code.
- Avoid unrelated cleanup in the same pull request.

## Pull request checklist

Before opening a pull request, make sure that:

- the code builds and tests successfully
- formatting and lint checks pass
- new behavior is covered by tests when appropriate
- documentation stays in sync with the code
- the change is scoped to one clear purpose

## Reporting issues

Use the issue templates when possible and include enough detail to reproduce the
problem or understand the requested change. For security-sensitive reports,
follow the process in SECURITY.md instead of opening a public issue.
