# Contributing

Thanks for considering a contribution.

## Local setup

```bash
python -m pip install -e .
python -m unittest discover -s tests
```

## Contribution guidelines

- Keep checks deterministic and local-first.
- Do not add network calls unless the user explicitly opts in.
- Do not execute README commands by default.
- Prefer small, explainable findings over broad rewrites.
- Add or update tests for every behavior change.

## Good first issues

- Add language-aware command parsing for more shells.
- Improve Markdown path detection without increasing false positives.
- Add fixtures for npm, pnpm, uv, and cargo projects.
- Add SARIF output for CI integrations.
