# Contributing

Issues and pull requests are welcome.

## Setup

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env
.venv/bin/uvicorn main:app --reload --port 8000
```

## Before opening a pull request

```bash
.venv/bin/python -m pyflakes main.py scripts/*.py tests/*.py
.venv/bin/python -m pytest
```

CI runs both on every push and pull request.

## Conventions

- Commit messages follow [Conventional Commits](https://www.conventionalcommits.org)
  (`feat:`, `fix:`, `docs:`, `chore:` …), as in the existing history.
- New integrations must be optional: import them lazily, read their settings
  from `.env`, add those settings to `.env.example`, and make the kiosk keep
  working when they're unset or unreachable.
- Anything that can start a physical print must fail safe. Refuse rather than
  print a stale or wrong file.
