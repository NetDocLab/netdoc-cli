"""Exit codes and error reporting, as relied upon by scripts."""

import pytest

from netdoc_cli import config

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
