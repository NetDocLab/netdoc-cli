"""Navigation and history of the interactive shell."""

from prompt_toolkit.application import create_app_session
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput


def run(state, context, line):
    """Execute one shell line."""
    from netdoc_cli.main import cli
    from netdoc_cli.shell import execute

    return execute(cli, state, context, line)


def test_contexts():
    """Entering and leaving a context, and quitting."""
    from netdoc_cli.state import State

    state, context = State(), []

    assert run(state, context, 'sites')
    assert context == ['sites']
    assert run(state, context, '..')
    assert context == []
    assert run(state, context, '..')  # Never quits
    assert run(state, context, 'sites')
    assert run(state, context, 'exit')
    assert context == []
    assert not run(state, context, 'quit')


def test_help_and_invalid_lines(capsys):
    """ "?" shows the help and bad lines are reported."""
    from netdoc_cli.state import State

    assert run(State(), ['sites'], 'list ?')
    assert 'Usage: netdoc sites list' in capsys.readouterr().out
    assert run(State(), [], 'sites "')
    assert 'No closing quotation' in capsys.readouterr().err
    assert run(State(), [], 'nope')
    assert 'No such command' in capsys.readouterr().err


def test_use_tenant_without_a_name_stops_impersonating():
    """ "use tenant" alone clears the tenant."""
    from netdoc_cli.state import State

    state = State(tenant='id', tenant_name='acme')

    run(state, [], 'use tenant')

    assert (state.tenant, state.tenant_name) == (None, None)


def run_session(typed):
    """Run a whole shell session with the given keys."""
    from netdoc_cli.main import cli
    from netdoc_cli.shell import run_shell
    from netdoc_cli.state import State

    with create_pipe_input() as pipe, create_app_session(input=pipe, output=DummyOutput()):
        pipe.send_text(typed)
        run_shell(cli, State())


def test_session(tmp_path):
    """A session writes a history readable by its owner only."""
    run_session('sites\nexit\nexit\n')

    history = tmp_path / 'netdoc' / 'history'
    assert history.stat().st_mode & 0o777 == 0o600
    assert '+sites' in history.read_text()


def test_session_without_a_writable_history(tmp_path, monkeypatch, capsys):
    """The shell starts even if the history cannot be written."""
    (tmp_path / 'file').write_text('')
    monkeypatch.setenv('XDG_CONFIG_HOME', str(tmp_path / 'file'))

    run_session('exit\n')

    assert 'history not saved' in capsys.readouterr().err


def test_secrets_stay_out_of_the_history(tmp_path):
    """Lines holding a secret are not saved."""
    from netdoc_cli.shell import SafeHistory

    history = SafeHistory(str(tmp_path / 'history'))
    history.store_string('--token abc sites list')
    history.store_string('--api-key abc sites list')
    history.store_string('--password=abc sites list')
    history.store_string('credentials create --ask-password')
    history.store_string('users update 1 --data \'{"password": "abc"}\'')
    history.store_string('credentials create --data \'{"label": "l", "Secret":"abc"}\'')
    history.store_string('users update 1 --data "{\\"password\\": \\"abc\\"}"')
    history.store_string('"--token" abc sites list')

    text = (tmp_path / 'history').read_text()
    assert 'abc' not in text
    assert '--ask-password' in text
