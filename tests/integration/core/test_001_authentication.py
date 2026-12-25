import json

from netdoc_cli import config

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
