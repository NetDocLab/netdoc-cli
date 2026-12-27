"""Entry point: global options, login/logout and the interactive shell."""

from __future__ import annotations

import sys

import click

from netdoc_cli import __version__, client, config
from netdoc_cli.commands import register
from netdoc_cli.importer import import_snapshot
from netdoc_cli.state import State


@click.group(invoke_without_command=True)
@click.option(
    '-c',
    '--config',
    'config_file',
    envvar='NETDOC_CONFIG',
    help='netdoc-collector style configuration file  [env: NETDOC_CONFIG]',
)
@click.option('--url', help='Server URL  [env: NETDOC_URL]')
@click.option('--token', '--api-key', help='API key  [env: NETDOC_TOKEN]')
@click.option('--username', help='Log in with username and password  [env: NETDOC_USERNAME]')
@click.option('--password', help='Visible to other users: prefer NETDOC_PASSWORD or the prompt')
@click.option(
    '--timeout',
    type=float,
    callback=lambda _ctx, _param, value: config.parse_timeout(value),
    help='Request timeout in seconds  [env: NETDOC_TIMEOUT]',
)
@click.option('--insecure', is_flag=True, help='Do not verify the TLS certificate')
@click.option('--tenant', envvar='NETDOC_TENANT', help='Act on a tenant, name or ID (superusers)')
@click.option('-o', '--output', type=click.Choice(['table', 'json']), help='Output format')
@click.option('--no-color', is_flag=True, help='Disable colors')
@click.version_option(__version__)
@click.pass_context
def cli(
    ctx: click.Context,
    config_file,
    url,
    token,
    username,
    password,
    timeout,
    insecure,
    tenant,
    output,
    no_color,
) -> None:
    """NetDoc command line interface. Without a command, open the shell."""
    options = {
        'url': url,
        'token': token,
        'username': username,
        'password': password,
        'timeout': timeout,
        'insecure': insecure,
    }
    state = ctx.obj
    first_run = state is None
    if first_run:
        settings = config.resolve(options, config_file)
        state = ctx.obj = State(
            url=settings.url,
            token=settings.token,
            username=settings.username,
            password=settings.password,
            api_key=None if settings.saved_token else settings.token,
            timeout=settings.timeout,
            insecure=settings.insecure,
        )
    else:
        # Inside the shell the session state wins over environment variables
        if ctx.get_parameter_source('tenant') == click.core.ParameterSource.ENVIRONMENT:
            tenant = None
        state = ctx.obj = _override(state, config_file, options)

    if tenant:
        state.tenant, state.tenant_name = tenant, None
    state.output = output or state.output
    state.no_color = no_color or state.no_color

    if ctx.invoked_subcommand is None:
        # Inside the shell (or in scripts) there is no second shell to open
        if not first_run or not sys.stdin.isatty():
            click.echo(ctx.get_help())
            return
        from netdoc_cli.shell import run_shell

        run_shell(cli, state)


def _override(state: State, config_file: str | None, options: dict) -> State:
    """Apply the options typed on a shell line on top of the session settings."""
    if config_file and click.get_current_context().get_parameter_source('config_file') != (
        click.core.ParameterSource.ENVIRONMENT
    ):
        raise click.UsageError('--config can only be given when starting netdoc')
    url = options['url']
    if url and url != state.url:
        # A new server: nothing of the current credentials is sent to it
        state = State(
            url=url,
            output=state.output,
            no_color=state.no_color,
            insecure=state.insecure,
            timeout=state.timeout,
            transport=state.transport,
        )
    if options['token']:
        state.token = state.api_key = options['token']
        state.username = state.password = None
    elif options['username']:
        state.token = state.api_key = None
        state.username, state.password = options['username'], options['password']
    state.insecure = options['insecure'] or state.insecure
    state.timeout = options['timeout'] or state.timeout
    return state


@cli.command()
@click.option('--username', help='Username (asked if not configured)')
@click.option('--api-key', 'ask_key', is_flag=True, help='Paste an API key instead of a password')
@click.pass_obj
def login(state: State, username: str | None, ask_key: bool) -> None:
    """Check the credentials and save the API key locally."""
    url = state.url or click.prompt('Server URL', err=True)
    token = click.prompt('API key', hide_input=True, err=True) if ask_key else None
    if not token and not username:
        token = state.api_key
    if token:
        client.check_token(url, token, **state.options())
    else:
        username = username or state.username or click.prompt('Username', err=True)
        password = state.password if username == state.username else None
        password = password or click.prompt('Password', hide_input=True, err=True)
        token = client.login(url, username, password, **state.options())
    state.url, state.token = url, token
    click.echo(f'Token saved in {config.save({"url": url, "token": token})}', err=True)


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
    """Entry point of the "netdoc" script."""
    cli(prog_name='netdoc')
