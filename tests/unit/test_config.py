"""Sources of the connection settings, and their priority."""

import pytest
from click.testing import CliRunner

URL = 'https://netdoc.test'


def write(path, **backend):
    """Write a netdoc-collector configuration file."""
    lines = ''.join(f'  {key}: {value}\n' for key, value in backend.items())
    path.write_text(f'workers: 5\noutput: ./output\nbackend:\n{lines}')


def resolve(options=None, path=None):
    """Resolve the settings, importing the module lazily."""
    from netdoc_cli import config

    return config.resolve(options or {}, path)


def test_collector_file_is_read(tmp_path):
    """The "backend" section of the file gives the settings."""
    write(tmp_path / 'config.yaml', url=URL, token='file', insecure='false', timeout=120)

    settings = resolve(path='config.yaml')

    assert (settings.url, settings.token) == (URL, 'file')
    assert (settings.insecure, settings.timeout) == (False, 120)


def test_priority(tmp_path, monkeypatch):
    """Options win over variables, which win over the file."""
    write(tmp_path / 'config.yaml', url=URL, token='file')
    monkeypatch.setenv('NETDOC_TOKEN', 'env')

    assert resolve(path='config.yaml').token == 'env'
    assert resolve({'token': 'option'}, 'config.yaml').token == 'option'


def test_password_in_a_higher_source_wins_over_a_file_token(tmp_path, monkeypatch):
    """Credentials come from the first source providing any."""
    write(tmp_path / 'config.yaml', url=URL, token='file')
    monkeypatch.setenv('NETDOC_USERNAME', 'bob')
    monkeypatch.setenv('NETDOC_PASSWORD', 'test-password')

    settings = resolve(path='config.yaml')

    assert (settings.token, settings.username, settings.password) == (None, 'bob', 'test-password')


def test_password_of_another_user_is_not_used(tmp_path):
    """A password is used only with the username written next to it."""
    write(tmp_path / 'config.yaml', url=URL, username='alice', password='test-password')

    assert resolve(path='config.yaml').password == 'test-password'
    assert resolve({'username': 'bob'}, 'config.yaml').password is None


def test_saved_token_only_for_its_server():
    """The saved token is never sent to another server."""
    from netdoc_cli import config

    config.save({'url': URL, 'token': 'saved'})

    assert resolve().token == 'saved'
    assert resolve({'url': 'https://other.test'}).token is None


def test_file_in_the_current_directory_is_not_read(tmp_path):
    """A file is read only when given explicitly."""
    from netdoc_cli import config

    write(tmp_path / 'config.yaml', url='https://other.test', token='planted', insecure='true')
    settings = resolve()
    assert (settings.url, settings.token, settings.insecure) == (None, None, False)

    config.save({'url': URL, 'token': 'saved'})
    settings = resolve()
    assert (settings.url, settings.token, settings.insecure) == (URL, 'saved', False)


@pytest.mark.parametrize('content', [None, 'backend: {password: test-password', 'backend: text'])
def test_explicit_file_must_be_valid(tmp_path, content):
    """A bad file is a usage error which does not quote its content."""
    from netdoc_cli.main import cli

    if content:
        (tmp_path / 'bad.yaml').write_text(content)

    result = CliRunner().invoke(cli, ['-c', 'bad.yaml', 'sites', 'list'])

    assert result.exit_code == 2
    assert 'Cannot read bad.yaml' in result.output
    assert 'test-password' not in result.output


@pytest.mark.parametrize('value', ['0', '-1', 'nan', 'inf'])
def test_invalid_timeout(monkeypatch, value):
    """Out of range timeouts are refused, from option or variable."""
    from netdoc_cli.main import cli

    result = CliRunner().invoke(cli, ['--url', URL, '--timeout', value, 'sites', 'list'])
    assert (result.exit_code, 'Invalid timeout' in result.output) == (2, True)

    monkeypatch.setenv('NETDOC_TIMEOUT', value)
    result = CliRunner().invoke(cli, ['--url', URL, 'sites', 'list'])
    assert (result.exit_code, 'Invalid timeout' in result.output) == (2, True)
