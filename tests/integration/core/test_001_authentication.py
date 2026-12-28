"""Login, logout and the sources of the credentials."""

import json

from click.testing import CliRunner
from rest_framework.authtoken.models import Token

from netdoc_cli import config
from netdoc_cli.main import cli
from netdoc_cli.state import State

from ..conftest import PASSWORD, Netdoc


def test_invalid_token(live_server, transactional_db):
    """A wrong API key is an authentication error."""
    Netdoc(live_server.url, 'invalid').run('sites', 'list', exit_code=3)


def test_login_and_logout(live_server, admin):
    """Login saves a private token and logout removes it."""
    anonymous = Netdoc(live_server.url)
    result = anonymous.invoke('login', '--username', 'conftest-admin', input=f'{PASSWORD}\n')
    assert result.exit_code == 0, result.output
    assert config.load()['token']
    assert (config.config_dir() / 'config.json').stat().st_mode & 0o777 == 0o600

    # The saved token is used when --token is not given
    assert anonymous.run('users', 'current')['username'] == 'conftest-admin'

    assert anonymous.invoke('logout').exit_code == 0
    assert 'token' not in json.loads((config.config_dir() / 'config.json').read_text())
    anonymous.run('users', 'current', exit_code=3)


def test_api_key_and_password_from_environment_and_file(live_server, admin, tmp_path, monkeypatch):
    """Variables and configuration file authenticate."""
    anonymous = Netdoc(live_server.url)

    monkeypatch.setenv('NETDOC_TOKEN', admin.token)
    assert anonymous.run('users', 'current')['username'] == 'conftest-admin'
    monkeypatch.delenv('NETDOC_TOKEN')

    monkeypatch.setenv('NETDOC_USERNAME', 'conftest-admin')
    monkeypatch.setenv('NETDOC_PASSWORD', PASSWORD)
    assert anonymous.run('users', 'current')['username'] == 'conftest-admin'
    monkeypatch.delenv('NETDOC_USERNAME')
    monkeypatch.delenv('NETDOC_PASSWORD')

    (tmp_path / 'config.yaml').write_text(
        f'backend:\n  url: {live_server.url}\n  token: {admin.token}\n'
    )
    result = CliRunner().invoke(cli, ['-c', 'config.yaml', 'users', 'current'])
    assert result.exit_code == 0, result.output

    monkeypatch.setenv('NETDOC_CONFIG', 'config.yaml')
    result = CliRunner().invoke(cli, ['users', 'current'])
    assert result.exit_code == 0, result.output


def test_login_with_api_key(live_server, admin):
    """Login accepts only a valid API key."""
    anonymous = Netdoc(live_server.url)
    assert anonymous.invoke('login', '--api-key', input='wrong\n').exit_code == 3
    result = anonymous.invoke('login', '--api-key', input=f'{admin.token}\n')
    assert result.exit_code == 0, result.output
    assert anonymous.run('users', 'current')['username'] == 'conftest-admin'


def test_username_and_password_are_exchanged_for_a_token(live_server, admin):
    """Credentials work without saving anything."""
    Token.objects.filter(user__username='conftest-admin').delete()

    args = ['--url', live_server.url, '--username', 'conftest-admin', '--password', PASSWORD]
    result = CliRunner().invoke(cli, [*args, 'sites', 'list'])

    assert result.exit_code == 0, result.output
    assert Token.objects.filter(user__username='conftest-admin').exists()
    assert not (config.config_dir() / 'config.json').exists()  # Only "login" saves it


def test_missing_password_without_a_terminal(live_server, admin):
    """Scripts get an error instead of a prompt."""
    args = ['--url', live_server.url, '--username', 'conftest-admin', 'sites', 'list']
    result = CliRunner().invoke(cli, args)

    assert result.exit_code == 2
    assert 'NETDOC_PASSWORD' in result.output


def test_other_server_on_a_shell_line_gets_no_credentials(admin):
    """Changing server drops the credentials."""
    # The same server under another address: with the session token it would answer
    other = admin.url.replace('localhost', '127.0.0.1')
    assert other != admin.url
    state = State(url=admin.url, token=admin.token)

    result = CliRunner().invoke(cli, ['--url', other, 'sites', 'list'], obj=state)

    assert result.exit_code == 3, result.output
