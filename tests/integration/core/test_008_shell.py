"""Interactive shell behaviour against the live server."""

from netdoc_cli.main import cli
from netdoc_cli.shell import execute
from netdoc_cli.state import State


def test_session_survives_a_failed_login(admin, capsys, monkeypatch):
    state = State(url=admin.url, token=admin.token)
    monkeypatch.setattr('click.termui.hidden_prompt_func', lambda _: 'wrong')

    execute(cli, state, [], 'login --username conftest-admin')
    execute(cli, state, [], 'login --help')
    execute(cli, state, [], 'logout --help')

    assert (state.url, state.token) == (admin.url, admin.token)
