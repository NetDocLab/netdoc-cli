from prompt_toolkit.document import Document

from netdoc_cli.main import cli
from netdoc_cli.shell import NetDocCompleter, execute, prompt_text
from netdoc_cli.state import State


def test_superuser_impersonates_a_tenant(superuser, admin):
    admin.run('sites', 'create', '--name', 'test-site')

    for value in ('conftest-tenant', admin.run('tenants', 'current')['id']):
        sites = superuser.run('--tenant', value, 'sites', 'list')
        assert 'test-site' in [site['name'] for site in sites['results']]


def test_superuser_needs_a_tenant(superuser):
    superuser.run('sites', 'list', exit_code=3)


def test_unknown_or_inactive_tenant(superuser):
    superuser.run('--tenant', 'nope', 'sites', 'list', exit_code=4)
    superuser.run('tenants', 'create', '--name', 'disabled', '--no-is-active')
    superuser.run('--tenant', 'disabled', 'sites', 'list', exit_code=1)


def test_regular_users_cannot_impersonate(admin):
    tenant_id = admin.run('tenants', 'current')['id']
    admin.run('--tenant', tenant_id, 'sites', 'list', exit_code=3)


def test_shell(superuser, tenant, capsys):
    state = State(url=superuser.url, token=superuser.token)
    completer = NetDocCompleter(cli, [], state)
    names = [c.text for c in completer.get_completions(Document('use tenant conf'), None)]
    assert names == ['conftest-tenant']

    context: list[str] = []
    execute(cli, state, context, 'use tenant conftest-tenant')
    assert prompt_text(state, context) == 'netdoc[conftest-tenant]> '
    execute(cli, state, context, 'sites')
    execute(cli, state, context, 'create --name from-shell')
    execute(cli, state, context, 'list')
    assert 'from-shell' in capsys.readouterr().out
