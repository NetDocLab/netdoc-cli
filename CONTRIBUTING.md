# Contributing to netdoc-cli

Thank you for your interest in contributing. This document covers the development
workflow, tooling, and conventions used in this project.

---

## Table of Contents

- [Requirements](#requirements)
- [Local Setup](#local-setup)
- [Project Structure](#project-structure)
- [Development Workflow](#development-workflow)
- [Commit Convention](#commit-convention)
- [Running Tests](#running-tests)
- [Code Quality](#code-quality)
- [Updating the SDK](#updating-the-sdk)
- [Releasing](#releasing)

---

## Requirements

- Python `>=3.12, <3.14`
- [Poetry](https://python-poetry.org/) for dependency management
- [netdoc-sdk](https://github.com/NetDocLab/netdoc-sdk) and the NetDoc backend
  (`netdoc`, private repository) checked out next to this one
- PostgreSQL, for the integration tests
- Go, used by pre-commit to build `yamlfmt`

```text
workspace/
├── netdoc/        # backend, maintainers only
├── netdoc-sdk/
└── netdoc-cli/
```

---

## Local Setup

```bash
git clone https://github.com/NetDocLab/netdoc-cli.git
git clone https://github.com/NetDocLab/netdoc-sdk.git
git clone https://github.com/NetDocLab/netdoc.git   # maintainers only
cd netdoc-cli

make install

# Install the git hooks
poetry run pre-commit install
poetry run pre-commit install --hook-type commit-msg

# Verify the setup
make lint
```

### Without access to the backend

`make install` needs the backend. To change the CLI and run the unit tests only:

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e . pytest pytest-cov
pytest -c tests/unit/pytest.ini --rootdir . tests/unit
```

The integration tests then run in the pipeline only.

---

## Project Structure

```text
├── src/netdoc_cli/
│   ├── main.py                    # global options, login, logout
│   ├── commands.py                # command tree built from the metadata
│   ├── _generated_operations.py   # GENERATED, do not edit
│   ├── columns.py                 # default table columns
│   ├── client.py                  # adapter over netdoc-sdk, exit codes
│   ├── config.py                  # settings sources and saved token
│   ├── state.py                   # session settings, tenant impersonation
│   ├── shell.py                   # interactive shell
│   ├── importer.py                # "import" command
│   └── output.py                  # table and JSON output
├── tests/
│   ├── unit/                      # skeleton: no netdoc-sdk, backend or network
│   └── integration/               # live backend and database
├── docs/                          # mkdocs; commands.md is GENERATED
├── update_data.py                 # generator
├── .github/workflows/
│   ├── ci.yml                     # runs on every pull request
│   └── cd.yml                     # runs on every push to main
├── pyproject.toml
└── Makefile
```

API calls go through netdoc-sdk, using its typed methods. Do not add HTTP calls,
authentication or retry logic to the CLI. Write code comments in English.
Every module, class, method and function, tests included, has a docstring; other
files start with a comment where the format allows it. One line saying what it is
for is usually enough: add the reason only when it is not obvious, and do not
repeat the code.

---

## Development Workflow

1. Create a branch, such as `fix/history-secrets` or `feat/export-command`.
2. Make a small, focused change and add or update the tests.
3. When the API changed, update netdoc-sdk first, then run
   `poetry run python update_data.py`.
4. Update `README.md` for hand written commands and options. A unit test checks
   that every option is mentioned.
5. Check locally: `make lint`, `make unit-test`, `make integration-test`, `make doc`.
   `make test` runs the first three.
6. Commit following the convention below.
7. Open a pull request against `main`.

The pipeline runs `make lint` and `make doc`, then the unit tests, the integration
tests and a Snyk scan. It is skipped when a pull request only changes `CHANGELOG.md`,
`.release-please-manifest.json` or `pyproject.toml`, as release pull requests do.

Outside CI, `make lint` fixes what it can and fails when it changed something: review
the changes and run it again.

---

## Commit Convention

This project follows [Conventional Commits](https://www.conventionalcommits.org/),
enforced by the `conventional-pre-commit` hook:

```text
<type>[optional scope]: <short description>
```

| Type | When to use | Version bump |
|---|---|---|
| `feat` | New feature | `minor` |
| `fix` | Bug fix | `patch` |
| `chore` | Maintenance, configuration | none |
| `docs` | Documentation only | none |
| `refactor` | Code change with no behaviour change | none |
| `test` | Add or update tests | none |
| `ci` | CI/CD pipeline changes | none |
| `build` | Build system, dependencies or packaging | none |
| `perf` | Performance improvement | none |

A `!` after the type or a `BREAKING CHANGE` footer marks an incompatible change.

Use the module or command name as scope: `client`, `commands`, `config`,
`shell`, `state`, `import`, `login`, `output`, `generator`, `deps`.

---

## Running Tests

The integration tests load the backend settings (the unit tests need none). Create a
`.env` file in the repository root, next to `pyproject.toml`. It is ignored by git:
never commit it.

```bash
# For local scripting (not needed by the tests)
DJANGO_DEFAULT_ADDR=0.0.0.0
DJANGO_DEFAULT_PORT=8000
DJANGO_USERNAME=superuser
DJANGO_PASSWORD=change-me

# Database configuration: a PostgreSQL user that can create databases
DB_NAME=netdoc
DB_USERNAME=netdoc
DB_PASSWORD=change-me
# Use host.docker.internal from a container, when PostgreSQL runs on the host
DB_HOST=localhost

# Django configuration for testing
DJANGO_ALLOWED_HOSTS='*'
DJANGO_SECRET_KEY='django-insecure-CHANGE-ME-IN-PRODUCTION'
DJANGO_ENCRYPTION_KEY='django-insecure-CHANGE-ME-IN-PRODUCTION-ERR='
CELERY_BROKER_URL='not-used-in-tests'
SECURE_SSL_REDIRECT='false'
SDK_STRICT='false'
```

Values in `.env` take precedence over variables already exported in the shell. The CI
has no `.env` file and takes the same settings from `ci.yml`.

The backend itself is started by the tests.

```bash
make unit-test
make integration-test

# A single file or test
poetry run pytest tests/integration/discovery/test_005_import.py --no-cov
```

The pipeline runs the integration tests in parallel and builds the database from the
models, without migrations. To do the same locally:

```bash
PYTEST_ADDOPTS="--nomigrations -n auto" make integration-test
```

`make unit-test` fails below 20% coverage: these tests do not aim at more.

- **Unit tests** cover the skeleton of the CLI: startup, command registration,
  options, configuration, output formatting and shell navigation. They replace
  netdoc-sdk with a fake module and use their own `tests/unit/pytest.ini`: anything
  which calls the API does not belong here. Keep them small and fast.
- **Integration tests** run the commands through netdoc-sdk against a live backend,
  and check the output, the exit code and the effect on the data. New features need
  one. A fake HTTP transport is used only for answers a real backend cannot give.

---

## Code Quality

```bash
make lint                                   # everything below, as in CI
poetry run ruff check .
poetry run ruff format .
poetry run mypy src/
poetry run pre-commit run --all-files
```

| Tool | Purpose |
|---|---|
| `ruff` | Linting and formatting |
| `mypy` | Static type checking |
| `bandit` | Security analysis |
| `markdownlint` | Markdown linting |
| `yamlfmt` | YAML formatting |

---

## Updating the SDK

The "Update SDK" workflow (Actions tab, "Run workflow") runs `make update` and lint on `main`, then opens a
pull request. The title is `feat: update SDK`, a minor release, when the code or `pyproject.toml`
changed, and `chore: update dependencies` otherwise. Change it to `feat!` for a breaking change.

The tests run in the pipeline of that pull request. GitHub starts it only after a user with write
access approves the workflow run from the pull request page. Do not merge before it passes.

---

## Releasing

Releases are automated. On every push to `main`, `release-please` opens or updates a
release pull request with the new version and `CHANGELOG.md`. Merging it creates the
tag and the GitHub release, then `cd.yml` builds the package and publishes it to PyPI.
Do not edit versions or the changelog by hand.
