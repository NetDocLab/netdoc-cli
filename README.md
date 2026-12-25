# NetDoc CLI

Command line interface for the NetDoc API: one-shot commands and interactive shell.

## Install

The CLI calls the API through the typed methods of
[netdoc-sdk](https://github.com/NetDocLab/netdoc-sdk). To work on both, also run
`pip install -e ../netdoc-sdk`.

```bash
python -m venv .venv && . .venv/bin/activate
make install
```

## Usage

```bash
netdoc --url https://netdoc.example.com login
netdoc                                   # interactive shell
netdoc devices list --vendor cisco
netdoc devices list --all -o json
netdoc sites create --name HQ --city Padova
netdoc credentials create --label lab --username admin --ask-password
```

Environment variables: `NETDOC_URL`, `NETDOC_TOKEN`, `NETDOC_TENANT`, `NO_COLOR`.

In the shell: type a group name to enter it, `..` to leave, `?` for help,
`use tenant <name>` to switch tenant.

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

The command claims the queued job, pushes every `*-meta.json` file and closes the
job.

- The collector must be active. The first run registers it, inactive.
- A discovery creates one job for each active collector and completes only when
  all of them are closed.
- Devices without a NetDoc ID need a credential: use `--credential <id>` when the
  metadata has none.

## Tenant impersonation (superusers)

```bash
netdoc --tenant acme devices list       # one command
NETDOC_TENANT=acme netdoc               # whole shell session
netdoc> use tenant acme                 # inside the shell
netdoc[acme]> tenants current           # check where you are
netdoc[acme]> use tenant                # stop
```

The tenant is never saved on disk.

## Shell completion

```bash
eval "$(_NETDOC_COMPLETE=bash_source netdoc)"             # ~/.bashrc
eval "$(_NETDOC_COMPLETE=zsh_source netdoc)"              # ~/.zshrc
_NETDOC_COMPLETE=fish_source netdoc | source              # config.fish
```

## Updating from the API

```bash
make update                                   # reads ../netdoc/docs/api/openapi.yaml
python update_data.py --spec path/to/openapi.yaml
python update_data.py --check                 # CI: fail if files are outdated
```

Commands are bound to the methods of the installed netdoc-sdk: when the API changes,
update the SDK first. The generator fails if a method is missing.

It writes `src/netdoc_cli/_generated_operations.py` and [docs/commands.md](docs/commands.md).
Default table columns are in `src/netdoc_cli/columns.py`.

Exit codes: 1 generic, 2 usage, 3 authentication, 4 not found, 5 validation, 6 connection.
