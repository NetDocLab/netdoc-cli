"""Exit codes and error reporting, as relied upon by scripts."""

import json

import httpx2 as httpx
import pytest
from click.testing import CliRunner
from netdoc_sdk.client import NetDocSyncClient

from netdoc_cli import config
from netdoc_cli._generated_operations import OPERATIONS
from netdoc_cli.main import cli
from netdoc_cli.state import State

from ..conftest import Netdoc


@pytest.mark.parametrize('content', ['{broken', '[]', '{"url": 1, "token": []}'])
def test_damaged_saved_login_is_ignored(admin, content):
    config.config_dir().mkdir(parents=True, exist_ok=True)
    (config.config_dir() / 'config.json').write_text(content, encoding='utf-8')
    assert admin.run('users', 'current')['username'] == 'conftest-admin'


def test_unknown_tenant_id_stops_the_command(superuser):
    unknown = '00000000-0000-0000-0000-000000000000'
    superuser.run('--tenant', unknown, 'audit-logs', 'list', exit_code=4)


@pytest.mark.parametrize('url', ['http://127.0.0.1:9', 'http://host:port', 'localhost:9'])
def test_unreachable_or_invalid_url(url):
    result = Netdoc(url, 'token').invoke('sites', 'list')
    assert result.exit_code == 6, f'{result.output}{result.exception!r}'
    assert result.stdout == ''


def test_wrong_password_is_an_authentication_error(live_server, admin):
    anonymous = Netdoc(live_server.url)
    result = anonymous.invoke('login', '--username', 'conftest-admin', input='wrong\n')
    assert result.exit_code == 3, result.output
    assert 'token' not in config.load()


def test_every_command_has_its_sdk_method():
    for operation in OPERATIONS:
        assert callable(getattr(NetDocSyncClient, operation['sdk_method'], None))


def test_identifier_cannot_change_the_path(admin):
    site = admin.run('sites', 'create', '--name', 'test-site')
    admin.run('sites', 'get', f'x/../{site["id"]}', exit_code=4)


def test_create_merges_data_and_options(admin):
    site = admin.run('sites', 'create', '--data', '{"name": "HQ"}', '--city', 'Padova')
    assert (site['name'], site['city']) == ('HQ', 'Padova')


def test_error_messages_cannot_drive_the_terminal(superuser):
    args = ['--url', superuser.url, '--token', superuser.token]
    args += ['--tenant', '\x1b[2J', 'sites', 'list']
    # Without color=True the test runner would strip the sequence by itself
    result = CliRunner().invoke(cli, args, color=True)
    assert result.exit_code == 4, result.output
    assert '[2J' in result.output
    assert '\x1b' not in result.output


def test_outdated_response_is_reported():
    # A real backend cannot be made to answer with missing fields
    transport = httpx.MockTransport(lambda _: httpx.Response(200, json={'id': 'secret-value'}))
    state = State(url='https://netdoc.test', token='t', transport=transport)
    result = CliRunner().invoke(cli, ['sites', 'get', '1'], obj=state)
    assert result.exit_code == 1
    assert 'netdoc-sdk may be outdated' in result.output
    assert 'secret-value' not in result.output


def test_json_output_cannot_drive_the_terminal(admin):
    description = 'a\x9b2Jb\x7f'
    admin.run('credentials', 'create', '--label', 'lab', '--description', description)

    result = admin.invoke('-o', 'json', 'credentials', 'list')

    assert '\x9b' not in result.stdout
    assert '\x7f' not in result.stdout
    assert json.loads(result.stdout)['results'][0]['description'] == description


def test_unwritable_configuration_directory(admin, tmp_path, monkeypatch):
    (tmp_path / 'file').write_text('')
    monkeypatch.setenv('XDG_CONFIG_HOME', str(tmp_path / 'file'))

    result = admin.invoke('login', '--api-key', input=f'{admin.token}\n')

    assert result.exit_code == 1, result.exception
    assert 'Cannot write' in result.output


def test_api_key_with_invalid_characters(live_server, transactional_db):
    result = Netdoc(live_server.url, 't\u00f2ken').invoke('sites', 'list')
    assert result.exit_code == 1, result.exception
    assert 'Invalid characters' in result.output


def test_login_to_an_unreachable_server_saves_nothing():
    result = Netdoc('http://127.0.0.1:9', 'token').invoke('login')

    assert result.exit_code == 6, result.output
    assert not (config.config_dir() / 'config.json').exists()
