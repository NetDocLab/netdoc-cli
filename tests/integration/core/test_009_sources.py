"""Sources of the connection settings and where the credentials are sent.

No backend is needed: the requests are captured by a fake HTTP transport.
Isolation from the user configuration comes from conftest.py.
"""

import httpx2 as httpx
import pytest
from click.testing import CliRunner

from netdoc_cli import config
from netdoc_cli.main import cli
from netdoc_cli.shell import SafeHistory
from netdoc_cli.state import State

URL = 'https://netdoc.test'


def write(path, **backend):
    lines = ''.join(f'  {key}: {value}\n' for key, value in backend.items())
    path.write_text(f'workers: 5\noutput: ./output\nbackend:\n{lines}')


def test_collector_file_is_read(tmp_path):
    write(tmp_path / 'config.yaml', url=URL, token='file', insecure='false', timeout=120)
    settings = config.resolve({}, 'config.yaml')
    assert (settings.url, settings.token) == (URL, 'file')
    assert (settings.insecure, settings.timeout) == (False, 120)


def test_priority(tmp_path, monkeypatch):
    write(tmp_path / 'config.yaml', url=URL, token='file')
    monkeypatch.setenv('NETDOC_TOKEN', 'env')
    assert config.resolve({}, 'config.yaml').token == 'env'
    assert config.resolve({'token': 'option'}, 'config.yaml').token == 'option'


def test_password_in_a_higher_source_wins_over_a_file_token(tmp_path, monkeypatch):
    write(tmp_path / 'config.yaml', url=URL, token='file')
    monkeypatch.setenv('NETDOC_USERNAME', 'bob')
    monkeypatch.setenv('NETDOC_PASSWORD', 'test-password')
    settings = config.resolve({}, 'config.yaml')
    assert (settings.token, settings.username, settings.password) == (None, 'bob', 'test-password')


def test_password_of_another_user_is_not_used(tmp_path):
    write(tmp_path / 'config.yaml', url=URL, username='alice', password='test-password')
    assert config.resolve({}, 'config.yaml').password == 'test-password'
    assert config.resolve({'username': 'bob'}, 'config.yaml').password is None


def test_saved_token_only_for_its_server():
    config.save({'url': URL, 'token': 'saved'})
    assert config.resolve({}).token == 'saved'
    assert config.resolve({'url': 'https://other.test'}).token is None


def test_explicit_file_must_be_valid(tmp_path):
    result = CliRunner().invoke(cli, ['-c', 'missing.yaml', 'sites', 'list'])
    assert result.exit_code == 2
    (tmp_path / 'bad.yaml').write_text('backend: {password: test-password')
    result = CliRunner().invoke(cli, ['-c', 'bad.yaml', 'sites', 'list'])
    assert result.exit_code == 2
    assert 'test-password' not in result.output


def test_file_in_the_current_directory_is_not_read(tmp_path):
    write(tmp_path / 'config.yaml', url='https://other.test', token='planted', insecure='true')
    settings = config.resolve({})
    assert (settings.url, settings.token, settings.insecure) == (None, None, False)

    config.save({'url': URL, 'token': 'saved'})
    settings = config.resolve({})
    assert (settings.url, settings.token, settings.insecure) == (URL, 'saved', False)


def server(requests):
    def handler(request):
        requests.append((request.url.path, request.headers.get('Authorization')))
        if request.url.path == '/api/v1/tokens/':
            return httpx.Response(200, json={'token': 'new'})
        return httpx.Response(200, json={'count': 0, 'next': None, 'results': []})

    return httpx.MockTransport(handler)


def test_username_and_password_are_exchanged_for_a_token():
    requests = []
    state = State(url=URL, username='bob', password='test-password', transport=server(requests))
    result = CliRunner().invoke(cli, ['sites', 'list'], obj=state)
    assert result.exit_code == 0, result.output
    assert requests == [('/api/v1/tokens/', None), ('/api/v1/sites/', 'Token new')]


def test_missing_password_without_a_terminal():
    state = State(url=URL, username='bob', transport=server([]))
    result = CliRunner().invoke(cli, ['sites', 'list'], obj=state)
    assert result.exit_code == 2
    assert 'NETDOC_PASSWORD' in result.output


def test_other_server_on_a_shell_line_gets_no_credentials():
    requests = []
    state = State(url=URL, token='secret', transport=server(requests))
    CliRunner().invoke(cli, ['--url', 'https://other.test', 'sites', 'list'], obj=state)
    assert requests == [('/api/v1/sites/', None)]


def test_secrets_stay_out_of_the_history(tmp_path):
    history = SafeHistory(str(tmp_path / 'history'))
    history.store_string('--token abc sites list')
    history.store_string('--password=abc sites list')
    history.store_string('credentials create --ask-password')
    history.store_string('users update 1 --data \'{"password": "abc"}\'')
    history.store_string('credentials create --data \'{"label": "l", "Secret":"abc"}\'')
    text = (tmp_path / 'history').read_text()
    assert 'abc' not in text
    assert '--ask-password' in text


@pytest.mark.parametrize('value', ['0', '-1', 'nan', 'inf'])
def test_invalid_timeout(monkeypatch, value):
    result = CliRunner().invoke(cli, ['--url', URL, '--timeout', value, 'sites', 'list'])
    assert (result.exit_code, 'Invalid timeout' in result.output) == (2, True)

    monkeypatch.setenv('NETDOC_TIMEOUT', value)
    result = CliRunner().invoke(cli, ['--url', URL, 'sites', 'list'])
    assert (result.exit_code, 'Invalid timeout' in result.output) == (2, True)
