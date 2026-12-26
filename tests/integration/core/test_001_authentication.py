import json

from click.testing import CliRunner

from netdoc_cli import config
from netdoc_cli.main import cli

from ..conftest import PASSWORD, Netdoc


def test_invalid_token(live_server, transactional_db):
    Netdoc(live_server.url, 'invalid').run('sites', 'list', exit_code=3)


def test_login_and_logout(live_server, admin):
    anonymous = Netdoc(live_server.url)
    result = anonymous.invoke('login', '--username', 'conftest-admin', input=f'{PASSWORD}\n')
    assert result.exit_code == 0, result.output
    assert config.load()['token']

    # The saved token is used when --token is not given
    assert anonymous.run('users', 'current')['username'] == 'conftest-admin'

    assert anonymous.invoke('logout').exit_code == 0
    assert 'token' not in json.loads((config.config_dir() / 'config.json').read_text())
    anonymous.run('users', 'current', exit_code=3)


def test_login_with_wrong_password(live_server, admin):
    result = Netdoc(live_server.url).invoke(
        'login', '--username', 'conftest-admin', input='wrong\n'
    )
    assert result.exit_code != 0
    assert 'token' not in config.load()


def test_api_key_and_password_from_environment_and_file(live_server, admin, tmp_path, monkeypatch):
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
    anonymous = Netdoc(live_server.url)
    assert anonymous.invoke('login', '--api-key', input='wrong\n').exit_code == 3
    result = anonymous.invoke('login', '--api-key', input=f'{admin.token}\n')
    assert result.exit_code == 0, result.output
    assert anonymous.run('users', 'current')['username'] == 'conftest-admin'
