# NetDoc CLI

Command line interface for the NetDoc API: one-shot commands and interactive shell.

## Install

Python 3.12 or 3.13 is required.

```bash
pip install netdoc-cli
```

To work on the code see [CONTRIBUTING.md](https://github.com/NetDocLab/netdoc-cli/blob/main/CONTRIBUTING.md).

## Usage

```bash
netdoc --url https://netdoc.example.com login
netdoc                                   # interactive shell
netdoc devices list --vendor cisco
netdoc devices list --all -o json
netdoc sites create --name HQ --city Padova
netdoc credentials create --label lab --username admin --ask-password
```

Every API command, with its options, is listed in the
[command reference](https://github.com/NetDocLab/netdoc-cli/blob/main/docs/commands.md).

## Global options

They come before the command: `netdoc [OPTIONS] COMMAND`.

| Option | Description |
|---|---|
| `-c`, `--config FILE` | Configuration file (env `NETDOC_CONFIG`). Only when starting `netdoc` |
| `--url URL` | Server URL |
| `--token`, `--api-key KEY` | API key. Visible to other users of the host: prefer the variable or `login` |
| `--username NAME` | Log in with username and password |
| `--password TEXT` | Visible to other users of the host: prefer the variable or the prompt |
| `--timeout SECONDS` | Request timeout, up to 86400: 30 by default, 300 for `import` |
| `--insecure` | Do not verify the TLS certificate |
| `--tenant NAME_OR_ID` | Act on a tenant, superusers only (env `NETDOC_TENANT`) |
| `-o`, `--output table\|json` | Output format |
| `--no-color` | Disable colors, like the `NO_COLOR` variable |
| `--version` | Show the version |

## Output

Data is written to stdout; prompts, warnings, progress and errors to stderr. With
`-o json` stdout holds the JSON document returned by the server. Commands with no
response body, such as deletions, print nothing on stdout.

`--columns` applies to table output only. `--all` collects every page starting from
the first one, ignoring `--page`.

## Authentication

Use an API key, or username and password. Every setting can be given in three ways,
in this order of priority:

| Option | Environment variable | Configuration file, under `backend` |
|---|---|---|
| `--url` | `NETDOC_URL` | `url` |
| `--token`, `--api-key` | `NETDOC_TOKEN` | `token` |
| `--username` | `NETDOC_USERNAME` | `username` |
| `--password` | `NETDOC_PASSWORD` | `password` |
| `--insecure` | `NETDOC_INSECURE` | `insecure` |
| `--timeout` | `NETDOC_TIMEOUT` | `timeout` |

Without any credential in these sources, the token saved by `netdoc login` is used,
for the same server only.

The file has the netdoc-collector format, so the two tools can share it; `username`
and `password` are read by the CLI only, and other keys are ignored. The file is read
only when given with `-c`, `--config` or `NETDOC_CONFIG`:

```bash
netdoc -c config.yaml sites list
```

A `config.yaml` in the current directory is not read automatically.

```yaml
backend:
  url: https://netdoc.example.com
  insecure: false
  timeout: 120
  token: <api-key>
  # or:
  # username: admin
  # password: <password>
```

Notes:

- The credentials come from the first source that has any; in the same source the
  API key wins over username and password.
- A missing password is asked interactively.
- Protect a file holding secrets (`chmod 600 config.yaml`) and do not commit it.
- The configuration file sets the server which receives your credentials, and can
  disable TLS verification: use only files you trust.

### login and logout

`netdoc login` asks what is missing, checks the credentials and saves the API key.

| Option | Description |
|---|---|
| `--username NAME` | Log in as this user |
| `--api-key` | Paste an API key instead of a password |

`netdoc logout` removes the locally saved token. It does not revoke it on the server,
and credentials from options, variables or the configuration file still apply.

The token is saved in `~/.config/netdoc/config.json` (or under `XDG_CONFIG_HOME`),
readable by its owner only.

## Interactive shell

Run `netdoc` without a command, in a terminal.

- Type a group name, such as `devices`, to enter it; `..`, `exit` or `quit` to leave.
  At the top level `exit`, `quit` or Ctrl-D close the shell.
- `TAB` completes, `?` shows help, Ctrl-C discards the line.
- `use tenant <name|id>` switches tenant, `use tenant` stops.
- Global options typed on a line apply to that line only. With another `--url`, no
  credential of the session is sent.

The history is saved next to the token. Lines with `--token`, `--api-key`,
`--password`, or a `password`, `secret` or `token` key in `--data`, are not saved.
When the history file cannot be written, the shell warns and keeps it in memory.

## Offline import

For networks without access to the backend, run netdoc-collector in stand-alone
mode, copy its output directory and import it. `import` does the collector's part
only, so create the discovery first, as admin or operator:

```bash
netdoc discoveries create                        # admin or operator token
export NETDOC_TOKEN=...                          # token of a collector user
netdoc import ./output --dry-run                 # check the files only
netdoc import ./output                           # most recent snapshot
netdoc import ./output/20261224-101500           # a specific snapshot
```

| Option | Description |
|---|---|
| `--collector-name NAME` | Name registered for the collector, default `netdoc-cli-import` |
| `--credential ID` | Credential of the new devices whose metadata has none |
| `--skip-invalid` | Import the valid files and skip the others (exit code 1) |
| `--dry-run` | Only check the files, do not contact the server |

The command claims the oldest queued job of the collector, pushes every `*-meta.json`
file and closes the job.

- The collector must be active. The first run registers it, inactive.
- A collector is bound to its user: using the user of a real collector renames it
  until its next heartbeat.
- A discovery creates one job for each active collector and completes only when
  all of them are closed.
- Devices without a NetDoc ID need a credential: use `--credential <id>` when the
  metadata has none.
- A device on which the collector failed is pushed with its logs only. The job is
  closed as failed when no device has data.
- `--tenant` does not apply: a collector works on its own tenant.
- Ctrl-C, `SIGTERM` and `SIGHUP` close the job as cancelled. While the job is being
  closed, `SIGTERM` and `SIGHUP` are ignored. A killed process
  (`SIGKILL`, power loss) or a lost connection can leave it open: no new discovery
  can be created until the backend closes it, and `discoveries cancel` is not enough.

## Tenant impersonation (superusers)

```bash
netdoc --tenant acme devices list       # one command
NETDOC_TENANT=acme netdoc               # whole shell session
netdoc> use tenant acme                 # inside the shell
netdoc[acme]> tenants current           # check where you are
netdoc[acme]> use tenant                # stop
```

The tenant must exist and be active. It is never saved on disk.

## Shell completion

```bash
eval "$(_NETDOC_COMPLETE=bash_source netdoc)"             # ~/.bashrc
eval "$(_NETDOC_COMPLETE=zsh_source netdoc)"              # ~/.zshrc
_NETDOC_COMPLETE=fish_source netdoc | source              # config.fish
```

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Success |
| 1 | Generic error, or operation aborted |
| 2 | Wrong usage or configuration |
| 3 | Authentication failed or permission denied |
| 4 | Not found |
| 5 | Invalid data refused by the server |
| 6 | Server unreachable or invalid URL |

`import` exits with 1 when some devices or files are not imported.

Errors go to stderr as `HTTP <status>: <message from the server>`, followed by one
indented `<field>: <messages>` line for each refused field.

## Updating from the API

```bash
make update                                   # upgrade SDK and backend, then regenerate
python update_data.py                         # reads ../netdoc/docs/api/openapi.yaml
python update_data.py --spec path/to/openapi.yaml
python update_data.py --check                 # fail if the generated files are outdated
```

Commands are bound to the methods of the installed netdoc-sdk: when the API changes,
update the SDK first. The generator fails if a method is missing.

It writes `src/netdoc_cli/_generated_operations.py` and `docs/commands.md`. Default
table columns are in `src/netdoc_cli/columns.py`.
