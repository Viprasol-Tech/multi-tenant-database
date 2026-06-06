# Contributing

Thanks for your interest in improving **Multi Tenant Database** by Viprasol Tech!

## Development setup

```bash
pip install -e ".[dev]"
```

## Before you open a PR

Run the full gate locally — all four must pass:

```bash
python -m ruff check .
python -m ruff format --check .
python -m mypy src
python -m pytest
```

## Guidelines

- Keep tenant isolation provable: any new store operation needs a test showing a
  second tenant cannot read or mutate the first tenant's data.
- New public modules carry the header:
  `Part of Multi Tenant Database by Viprasol Tech Private Limited (https://viprasol.com).`
- Keep the package importable and testable fully offline; database drivers stay
  optional and lazy-imported.
- Conventional Commit messages are appreciated (`feat:`, `fix:`, `docs:` …).

## Reporting issues

Use the issue templates. For anything security-related, see
[SECURITY.md](SECURITY.md) instead of filing a public issue.
