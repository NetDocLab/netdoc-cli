"""Interactive shell behaviour against the live server."""

from netdoc_cli.main import cli
from netdoc_cli.shell import execute
from netdoc_cli.state import State

from ..conftest import PASSWORD


def test_session_survives_a_failed_login(admin, capsys, monkeypatch):
    state = State(url=admin.url, token=admin.token)
    monkeypatch.setattr('click.termui.hidden_prompt_func', lambda _: 'wrong')

    execute(cli, state, [], 'login --username conftest-admin')
    execute(cli, state, [], 'login --help')
    execute(cli, state, [], 'logout --help')

    assert (state.url, state.token) == (admin.url, admin.token)


def test_interrupted_tenant_switch_keeps_the_shell_open(superuser, monkeypatch):
    def interrupt(*_):
        raise KeyboardInterrupt

    monkeypatch.setattr(State, 'select_tenant', interrupt)
    state = State(url=superuser.url, token=superuser.token)
    assert execute(cli, state, [], 'use tenant acme')


def test_login_and_logout_update_the_session(admin, monkeypatch):
    monkeypatch.setattr('click.termui.hidden_prompt_func', lambda _: PASSWORD)
    state = State(url=admin.url)

    execute(cli, state, [], 'login --username conftest-admin')
    assert state.token

    execute(cli, state, [], 'logout')
    assert state.token is None
