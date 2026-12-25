"""Entry point: global options, login/logout and the interactive shell."""

from __future__ import annotations

import sys

import click

from netdoc_cli import __version__, client, config
from netdoc_cli.commands import register
from netdoc_cli.importer import import_snapshot
from netdoc_cli.state import State


@click.group(invoke_without_command=True)
@click.option('--url', envvar='NETDOC_URL', help='Server URL')
@click.option('--token', envvar='NETDOC_TOKEN', help='API token (prefer the env variable)')
@click.option('--tenant', envvar='NETDOC_TENANT', help='Act on a tenant, name or ID (superusers)')
@click.option('-o', '--output', type=click.Choice(['table', 'json']), help='Output format')
@click.option('--insecure', is_flag=True, help='Do not verify the TLS certificate')
@click.option('--no-color', is_flag=True, help='Disable colors')
@click.version_option(__version__)
@click.pass_context
def cli(ctx: click.Context, url, token, tenant, output, insecure, no_color) -> None:
    """NetDoc command line interface. Without a command, open the shell."""
    state = ctx.obj
    first_run = state is None
    if not first_run:
        # Inside the shell the session state wins over environment variables
        from_env = click.core.ParameterSource.ENVIRONMENT
        url = None if ctx.get_parameter_source('url') == from_env else url
        token = None if ctx.get_parameter_source('token') == from_env else token
        tenant = None if ctx.get_parameter_source('tenant') == from_env else tenant
    if first_run:
        saved = config.load()
        url = url or saved.get('url')
        # Never send the saved token to a different server
        if not token and url == saved.get('url'):
            token = saved.get('token')
        state = ctx.obj = State(url=url, token=token)
    elif url and url != state.url:
        state = ctx.obj = State(url=url, output=state.output, no_color=state.no_color)

    state.token = token or state.token
    if tenant:
        state.tenant, state.tenant_name = tenant, None
    state.output = output or state.output
    state.insecure = insecure or state.insecure
    state.no_color = no_color or state.no_color

    if ctx.invoked_subcommand is None:
        # Inside the shell (or in scripts) there is no second shell to open
        if not first_run or not sys.stdin.isatty():
            click.echo(ctx.get_help())
            return
        from netdoc_cli.shell import run_shell

        run_shell(cli, state)


@cli.command()
@click.option('--username', prompt=True)
@click.pass_obj
def login(state: State, username: str) -> None:
    """Get an API token and save it locally."""
    url = state.url or click.prompt('Server URL')
    password = click.prompt('Password', hide_input=True)
    token = client.login(
        url, username, password, verify=not state.insecure, transport=state.transport
    )
    saved = {'url': url, 'token': token}
    state.url, state.token = url, token
    click.echo(f'Token saved in {config.save(saved)}', err=True)


@cli.command()
@click.pass_obj
def logout(state: State) -> None:
    """Remove the locally saved token."""
    saved = config.load()
    saved.pop('token', None)
    config.save(saved)
    state.token = None


cli.add_command(import_snapshot)
register(cli)


def main() -> None:
    cli(prog_name='netdoc')
