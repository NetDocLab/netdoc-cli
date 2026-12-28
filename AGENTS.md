# AGENTS.md

Instructions for coding agents working on netdoc-cli, the open source command line
interface for NetDoc, built on netdoc-sdk. Setup, project structure and `.env` are
described in CONTRIBUTING.md: read it first.

## Language

English everywhere: code, comments, documentation, branch names, commits, PRs, reviews.

## Principles

- KISS: short, explicit, readable code. No abstractions, options or dependencies that
  are not needed today.
- The project is still in testing: no code kept only for backward compatibility.
- Every file, class, method and function, tests included, has a brief comment. Say why
  only when it is not obvious.

## Ask before

- Deleting unused code, options or dependencies. List file and line, reason and risk.
  Check dynamic uses first, as commands are built from metadata.
- Deleting a test that has no equivalent, or lowering the coverage threshold.
- Changing the public interface: command and option names, output format, exit codes,
  environment variables and configuration files. Users' scripts depend on them.

## Rules

- Never edit `_generated_operations.py` or `docs/commands.md` by hand: change
  `update_data.py` and run it.
- Call the API only through the typed methods of netdoc-sdk: no HTTP calls,
  authentication or retry logic in the CLI. A missing method belongs in the SDK.
- Do not edit `CHANGELOG.md` or version numbers (release-please manages them).
- Update dependencies only for security reasons.
- Keep netdoc-sdk without an upper version bound.
- `.gitignore` is shared by all NetDoc components: keep entries unused here.
- Keep `[tool.poetry] name` in `pyproject.toml`: the dev SBOM needs it.
- Keep Django out of `tests/unit`, which has its own `pytest.ini`: unit tests must run
  without netdoc-sdk, settings, database or network.
- Never publish private backend details in this repository.

## Tests

- `tests/unit`: the skeleton only (startup, command registration, options,
  configuration, output, shell navigation), with a fake netdoc-sdk. Minimal and fast.
- `tests/integration`: from the command line to the backend database, through
  netdoc-sdk; check the output, the exit code and the effect on the data.
- Tests run in parallel in CI: they must not depend on each other or share files.

## Before opening a PR

Run `make lint`, `make unit-test`, `make integration-test` and `make doc`. Do not
weaken or skip tests to make them pass. Say what you could not run.

## Code review

Follow this section when asked for a code review.

Before starting, read:

- NetDocLab/netdoc (private backend): `openapi.yaml` and the integration test environment
- NetDocLab/netdoc-sdk: the methods, models and exceptions the CLI uses
- NetDocLab/netdoc-collector: how its integration tests exercise the backend
- `Makefile` and `.github/workflows`: how tests run

If you cannot access one of these repositories, stop and say so.

Review the whole repository on `main` and open a pull request with the fixes.

### What to check

1. Security: passwords and tokens in output, logs, exceptions, shell history and saved
   files; file permissions; TLS verification; secrets in the repository and CI;
   vulnerable dependencies.
2. Correctness: errors to messages and exit codes, timeouts, pagination, empty
   responses, input validation.
3. Consistency: same behavior from the command line and the interactive shell; commands
   and options match `openapi.yaml`.
4. Generator: `update_data.py` is simple and its output reproducible.
5. Packaging: minimal runtime dependencies, test and development ones in the dev group,
   correct metadata and URLs.
6. Documentation: README, docs/ and mkdocs match the code, examples work, no duplication.
7. CONTRIBUTING.md: structure, test suites, files and commands match the repository.
8. Simplicity: redundant, duplicated or needlessly complex code, unused code, code kept
   only for backward compatibility (state the impact on users).
9. Comments: missing, wrong, outdated or verbose ones.

### Test review

1. Map the existing tests: commands, options, user roles and error cases covered.
2. Fix weak or missing asserts, duplication, repeated fixtures, wrong names or folders.
3. Add the missing ones: uncovered commands, token and password authentication, role
   permissions, tenant isolation, HTTP errors, pagination, unreachable backend.

If a new test finds a bug, fix it only if the fix is small; otherwise report it.

### What goes where

- In the PR: documentation, comments, tests, small fixes and local simplifications that
  do not change behavior. Unused code only after confirmation, in separate commits.
  Carry on with the rest of the review while waiting.
- In the report only: large refactorings, design choices, breaking changes.

### Report (PR description)

- Problems found, by severity, with file and line
- What was fixed and what is left to decide
- Unused code: removed after confirmation, or still waiting
- Tests: changed, moved or added, and what is still uncovered
- Commands run with their result, and what could not be verified

## Git

Conventional Commits, one change per commit, comment-only changes apart. Never merge
the PR.
