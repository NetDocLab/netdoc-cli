"""Interactive shell behaviour against the live server."""

from prompt_toolkit.document import Document

from netdoc_cli import config
from netdoc_cli.main import cli
from netdoc_cli.shell import NetDocCompleter, SafeHistory, execute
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


def test_secrets_stay_out_of_the_history(tmp_path):
    history = SafeHistory(str(tmp_path / 'history'))
    history.store_string('--token abc sites list')
    history.store_string('--password=abc sites list')
    history.store_string('credentials create --ask-password')
    history.store_string('users update 1 --data \'{"password": "abc"}\'')
    history.store_string('credentials create --data \'{"label": "l", "Secret":"abc"}\'')
    history.store_string('users update 1 --data "{\\"password\\": \\"abc\\"}"')
    history.store_string('"--token" abc sites list')
    text = (tmp_path / 'history').read_text()
    assert 'abc' not in text
    assert '--ask-password' in text


def test_contexts_keep_options_local_to_the_line(admin, capsys):
    state = State(url=admin.url, token=admin.token)
    context: list[str] = []

    assert execute(cli, state, context, 'sites')
    assert context == ['sites']
    assert execute(cli, state, context, 'list -o json')
    assert state.output == 'table'
    assert execute(cli, state, context, 'exit')
    assert context == []
    assert not execute(cli, state, context, 'exit')


def test_shell_tenant_wins_over_environment(superuser, tenant, monkeypatch, capsys):
    superuser.run('tenants', 'create', '--name', 'other')
    monkeypatch.setenv('NETDOC_TENANT', 'other')
    state = State(url=superuser.url, token=superuser.token)

    execute(cli, state, [], 'use tenant conftest-tenant')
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
