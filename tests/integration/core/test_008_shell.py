"""Interactive shell behaviour against the live server."""

import json

from prompt_toolkit.application import create_app_session
from prompt_toolkit.document import Document
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

from netdoc_cli import config
from netdoc_cli.main import cli
from netdoc_cli.shell import NetDocCompleter, execute, prompt_text, run_shell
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


def test_contexts_keep_options_local_to_the_line(admin, capsys):
    admin.run('sites', 'create', '--name', 'test-site')
    state = State(url=admin.url, token=admin.token)
    context: list[str] = []

    execute(cli, state, context, 'sites')
    execute(cli, state, context, 'list -o json')
    names = [site['name'] for site in json.loads(capsys.readouterr().out)['results']]
    assert 'test-site' in names
    execute(cli, state, context, 'list')
    assert 'site_type' in capsys.readouterr().out  # Back to a table
    assert state.output == 'table'


def test_shell_tenant_wins_over_environment(superuser, tenant, monkeypatch, capsys):
    superuser.run('tenants', 'create', '--name', 'other')
    monkeypatch.setenv('NETDOC_TENANT', 'other')
    state = State(url=superuser.url, token=superuser.token)

    execute(cli, state, [], 'use tenant conftest-tenant')
    assert prompt_text(state, []) == 'netdoc[conftest-tenant]> '
    execute(cli, state, ['sites'], 'create --name from-shell')
    execute(cli, state, ['sites'], 'list')
    assert 'from-shell' in capsys.readouterr().out
    execute(cli, state, [], '-o json tenants current')
    assert '"conftest-tenant"' in capsys.readouterr().out
    execute(cli, state, [], 'use tenant nope')
    assert state.tenant == str(tenant.id)  # Unchanged after a failed switch
    execute(cli, state, [], 'use tenant')
    assert state.tenant is None


def completions(completer, text):
    return [item.text for item in completer.get_completions(Document(text), None)]


def test_tenant_completion(superuser, tenant):
    superuser.run('tenants', 'create', '--name', 'Big Corp')
    completer = NetDocCompleter(cli, [], State(url=superuser.url, token=superuser.token))

    assert 'use' in completions(completer, 'us')
    assert completions(completer, 'use tenant conf') == ['conftest-tenant']
    assert completions(completer, 'use ') == ['tenant']
    assert completions(completer, "use tenant 'big c") == ["'Big Corp'"]


def test_tenant_completion_is_empty_for_other_users(admin):
    completer = NetDocCompleter(cli, [], State(url=admin.url, token=admin.token))
    assert completions(completer, 'use tenant ') == []


def test_logout_keeps_the_session_server(admin):
    config.save({'url': 'https://other.test', 'token': 'saved'})
    state = State(url=admin.url, token=admin.token)

    execute(cli, state, [], 'logout')

    assert (state.url, state.token) == (admin.url, None)


def test_session_logs_in_once_and_selects_the_tenant(superuser, admin, capsys):
    admin.run('sites', 'create', '--name', 'test-site')
    state = State(
        url=admin.url,
        username='conftest-superuser',
        password=PASSWORD,
        tenant='conftest-tenant',
    )

    with create_pipe_input() as pipe, create_app_session(input=pipe, output=DummyOutput()):
        pipe.send_text('sites list\nexit\n')
        run_shell(cli, state)

    assert 'test-site' in capsys.readouterr().out
    assert state.token
    assert state.tenant_name == 'conftest-tenant'
