import json

import httpx2 as httpx
import pytest
from click.testing import CliRunner
from netdoc_sdk.client import NetDocSyncClient
from prompt_toolkit.document import Document

from netdoc_cli._generated_operations import OPERATIONS
from netdoc_cli.main import cli
from netdoc_cli.shell import NetDocCompleter, execute, prompt_text
from netdoc_cli.state import State


@pytest.fixture(autouse=True)
def _isolated_config(tmp_path, monkeypatch):
    monkeypatch.setenv('XDG_CONFIG_HOME', str(tmp_path))


def make_state(handler):
    return State(url='https://netdoc.test', token='t', transport=httpx.MockTransport(handler))


def invoke(args, handler, **kwargs):
    return CliRunner().invoke(cli, args, obj=make_state(handler), **kwargs)


STAMPS = {'created_at': '2026-01-01T00:00:00Z', 'updated_at': '2026-01-01T00:00:00Z'}
SITE = {'id': '1', 'name': 'HQ', 'is_default': False, **STAMPS}
SITE_ROW = {
    **SITE,
    'site_type': 'datacenter',
    'address': '',
    'city': '',
    'region': '',
    'country': '',
    'matching_rule': '',
    'sibling_order': 0,
}
CREDENTIAL = {'id': '1', 'label': 'lab', **STAMPS}


def page(results, has_next=False):
    return {
        'count': 2,
        'next': 'https://netdoc.test/api/v1/sites/?page=2' if has_next else None,
        'previous': None,
        'results': results,
    }


def test_list_filters_and_table():
    def handler(request):
        assert request.url.path == '/api/v1/devices/'
        assert request.url.params['vendor'] == 'cisco'
        assert request.headers['Authorization'] == 'Token t'
        return httpx.Response(200, json=page([{'hostname': 'sw1\x1b[2J', 'interface_count': 2}]))

    result = invoke(['devices', 'list', '--vendor', 'cisco'], handler)
    assert result.exit_code == 0, result.output
    assert 'sw1' in result.output
    assert '\x1b' not in result.output


def test_all_pages_as_json():
    def handler(request):
        number = request.url.params['page']
        return httpx.Response(200, json=page([{**SITE_ROW, 'id': number}], has_next=number == '1'))

    result = invoke(['sites', 'list', '--all', '-o', 'json'], handler)
    assert [item['id'] for item in json.loads(result.stdout)['results']] == ['1', '2']


def test_create_merges_data_and_options():
    def handler(request):
        assert json.loads(request.content) == {'name': 'HQ', 'city': 'Padova'}
        return httpx.Response(201, json=SITE)

    result = invoke(['sites', 'create', '--data', '{"name": "HQ"}', '--city', 'Padova'], handler)
    assert result.exit_code == 0, result.output


def test_secret_is_prompted():
    def handler(request):
        assert json.loads(request.content) == {'label': 'lab', 'password': 'pw'}
        return httpx.Response(201, json=CREDENTIAL)

    args = ['credentials', 'create', '--label', 'lab', '--ask-password']
    result = invoke(args, handler, input='pw\n')
    assert result.exit_code == 0, result.output


def test_delete_needs_confirmation():
    def handler(request):
        raise AssertionError('must not be called')

    assert invoke(['sites', 'delete', '1'], handler, input='n\n').exit_code == 1


def test_identifier_cannot_change_the_path():
    def handler(request):
        assert request.url.raw_path == b'/api/v1/sites/a%2Fb/'
        return httpx.Response(200, json={**SITE, 'id': 'a/b'})

    assert invoke(['sites', 'get', 'a/b'], handler).exit_code == 0


def test_not_found_exit_code():
    result = invoke(['sites', 'get', '1'], lambda _: httpx.Response(404, json={'detail': 'no'}))
    assert result.exit_code == 4


def test_login_saves_the_token(tmp_path):
    def handler(request):
        assert request.url.path == '/api/v1/tokens/'
        return httpx.Response(200, json={'token': 'abc'})

    result = invoke(['login', '--username', 'u'], handler, input='pw\n')
    assert result.exit_code == 0, result.output
    assert json.loads((tmp_path / 'netdoc/config.json').read_text())['token'] == 'abc'


def test_empty_response():
    result = invoke(['sites', 'delete', '1', '--yes'], lambda _: httpx.Response(204))
    assert result.exit_code == 0, result.output


TENANT_ID = '6f9619ff-8b86-4d01-b42d-00cf4fc964ff'
TENANT = {
    'id': TENANT_ID,
    'name': 'acme',
    'is_active': True,
    'log_retention_days': 30,
    'max_snapshots': 10,
    'snapshot_retention_days': 30,
    **STAMPS,
}


def tenant_api(request):
    if request.url.path == '/api/v1/tenants/':
        assert 'X-Tenant-ID' not in request.headers
        wanted = request.url.params['name']
        return httpx.Response(200, json=page([TENANT] if wanted == 'acme' else []))
    assert request.headers['X-Tenant-ID'] == TENANT_ID
    return httpx.Response(200, json=page([]))


def test_tenant_by_name():
    result = invoke(['--tenant', 'acme', 'sites', 'list'], tenant_api)
    assert result.exit_code == 0, result.output


def test_unknown_tenant_stops_the_command():
    result = invoke(['--tenant', 'nope', 'sites', 'list'], tenant_api)
    assert result.exit_code == 4


def test_shell_impersonation_wins_over_environment(monkeypatch):
    monkeypatch.setenv('NETDOC_TENANT', 'other')
    state, context = make_state(tenant_api), []
    execute(cli, state, context, 'use tenant acme')
    assert prompt_text(state, context) == 'netdoc[acme]> '
    execute(cli, state, context, 'sites list')  # The handler checks the header
    execute(cli, state, context, 'use tenant nope')
    assert state.tenant == TENANT_ID  # Unchanged after a failed switch
    execute(cli, state, context, 'use tenant')
    assert prompt_text(state, context) == 'netdoc> '


def completions(completer, text):
    return [item.text for item in completer.get_completions(Document(text), None)]


def test_use_completion():
    tenants = [{**TENANT, 'name': name} for name in ('acme', 'Big Corp')]
    state = make_state(lambda _: httpx.Response(200, json=page(tenants)))
    completer = NetDocCompleter(cli, [], state)
    assert 'use' in completions(completer, 'us')
    assert completions(completer, 'use ') == ['tenant']
    assert completions(completer, 'use tenant a') == ['acme']
    assert completions(completer, 'use tenant ') == ["'Big Corp'", 'acme']
    assert completions(completer, "use tenant 'big c") == ["'Big Corp'"]


def test_use_completion_for_non_superusers():
    state = make_state(lambda _: httpx.Response(403, json={'detail': 'no'}))
    assert completions(NetDocCompleter(cli, [], state), 'use tenant ') == []


def test_outdated_response_is_reported():
    result = invoke(['sites', 'get', '1'], lambda _: httpx.Response(200, json={'id': '1'}))
    assert result.exit_code == 1
    assert 'netdoc-sdk may be outdated' in result.output


def test_every_command_has_its_sdk_method():
    for operation in OPERATIONS:
        assert callable(getattr(NetDocSyncClient, operation['sdk_method'], None))


def test_shell_contexts():
    state = make_state(lambda _: httpx.Response(200, json=page([])))
    context = []
    assert execute(cli, state, context, 'devices')
    assert context == ['devices']
    assert execute(cli, state, context, 'list -o json')
    assert state.output == 'table'
    assert execute(cli, state, context, 'exit')
    assert context == []
    assert not execute(cli, state, context, 'exit')


def test_error_messages_cannot_drive_the_terminal():
    def handler(_):
        return httpx.Response(404, json={'detail': '\x1b[2J'})

    # Without color=True the test runner would strip the sequence by itself
    result = invoke(['sites', 'get', '1'], handler, color=True)
    assert '[2J' in result.output
    assert '\x1b' not in result.output
