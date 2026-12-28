"""Offline import of a netdoc-collector snapshot into the live backend."""

import json
import signal

import click
import pytest
from netdoc_sdk.client import NetDocSyncClient

from netdoc_cli.client import Client

from ..conftest import Netdoc
from ..data import RAW_PAYLOAD

# Log entry with every key written by netdoc-collector, null values included
LOG = {
    'level': 'INFO',
    'message': 'collected',
    'module': 'tasks',
    'func_name': 'discovery_task',
    'line_no': 1,
    'process': 1,
    'thread_name': 'MainThread',
    'exception_type': None,
}


def write_meta(directory, name, **values):
    """Write a metadata file with the same keys used by netdoc-collector."""
    directory.mkdir(parents=True, exist_ok=True)
    meta = {
        'name': name,
        'username': 'admin',
        'discovery_address': '192.0.2.1',
        'discovery_mode': 'netmiko:cisco:ios:ssh',
        'canonical_device': None,
        'credential': None,
        'raw_payload': RAW_PAYLOAD,
        'logs': [LOG],
        **values,
    }
    (directory / f'{name}-meta.json').write_text(json.dumps(meta), encoding='utf-8')


@pytest.fixture
def credential(admin):
    """ID of a device credential."""
    args = ('credentials', 'create', '--label', 'lab', '--username', 'admin', '--ask-password')
    return admin.run(*args, input='device-password\n')['id']


@pytest.fixture
def known_device(admin, credential):
    """ID of a canonical device already in the backend."""
    site = admin.run('sites', 'create', '--name', 'test-site')
    return admin.run(
        'canonical-devices',
        'create',
        '--label',
        'r1',
        '--discovery-mode',
        'netmiko:cisco:ios:ssh',
        '--is-discoverable',
        '--identifiers',
        '{"hostname": "r1"}',
        '--site',
        site['id'],
        '--credential',
        credential,
    )['id']


@pytest.fixture
def default_signals():
    """The signal tests must not depend on the caller, as when run under nohup."""
    previous = {s: signal.signal(s, signal.SIG_DFL) for s in (signal.SIGHUP, signal.SIGTERM)}
    yield
    for signum, handler in previous.items():
        signal.signal(signum, handler)


def activate(admin, importer, snapshot, *options):
    """The first import only registers the collector, which an admin enables."""
    result = importer.invoke('import', str(snapshot), *options)
    assert result.exit_code == 1, result.output
    assert 'is not active' in result.output
    registered = admin.run('collectors', 'list')['results'][0]
    admin.run('collectors', 'update', registered['id'], '--is-active')


def test_import_known_device(admin, importer, known_device, tmp_path):
    """The latest snapshot completes the discovery."""
    snapshot = tmp_path / 'output' / '20260201-000000'
    write_meta(snapshot, 'r1', canonical_device=known_device)
    # Only the latest snapshot is imported: this file would be refused
    write_meta(tmp_path / 'output' / '20260101-000000', 'old')
    activate(admin, importer, snapshot)
    run = admin.run('discoveries', 'create')

    result = importer.invoke('import', str(tmp_path / 'output'))

    assert result.exit_code == 0, result.output
    assert result.stdout == ''  # Progress goes to stderr
    assert admin.run('discoveries', 'get', run['id'])['status'] == 'completed'
    assert admin.run('devices', 'list')['count'] == 1


def test_import_new_device_and_failed_device(admin, importer, known_device, credential, tmp_path):
    """New devices and logs-only devices are pushed."""
    write_meta(tmp_path, 'new')
    # A device on which the collector failed has no payload, only logs
    write_meta(tmp_path, 'r1', canonical_device=known_device, raw_payload=None)
    activate(admin, importer, tmp_path, '--credential', credential)
    run = admin.run('discoveries', 'create')

    result = importer.invoke('import', str(tmp_path), '--credential', credential)

    assert result.exit_code == 0, result.output
    assert 'OK (logs only)' in result.output
    assert admin.run('discoveries', 'get', run['id'])['status'] == 'completed'
    assert admin.run('devices', 'list')['count'] == 1


def test_rejected_device_is_reported_and_job_closed(admin, importer, known_device, tmp_path):
    """A refused device does not stop the others."""
    write_meta(tmp_path, 'r1', canonical_device=known_device)
    write_meta(tmp_path, 'unknown', canonical_device='00000000-0000-0000-0000-000000000000')
    activate(admin, importer, tmp_path)
    run = admin.run('discoveries', 'create')

    result = importer.invoke('import', str(tmp_path))

    assert result.exit_code == 1, result.output
    assert '1 of 2 devices not imported' in result.output
    assert admin.run('discoveries', 'get', run['id'])['status'] == 'completed'


def test_import_without_a_discovery(admin, importer, known_device, tmp_path):
    """Import never creates the discovery."""
    write_meta(tmp_path, 'r1', canonical_device=known_device)
    activate(admin, importer, tmp_path)

    result = importer.invoke('import', str(tmp_path))

    assert result.exit_code == 1, result.output
    assert 'No job to claim' in result.output
    assert admin.run('discoveries', 'list')['count'] == 0  # The run stays manual


@pytest.mark.parametrize(
    'content',
    [
        '{"canonical_device": "x", "raw_payload": "text"}',
        '{"canonical_device": "x", "raw_payload": {"value": NaN}}',
        '{"canonical_device": "x", "logs": {"message": "not a list"}}',
        '[' * 100_000,
        'not json',
    ],
    ids=['payload-type', 'nan', 'logs-type', 'nesting', 'syntax'],
)
def test_invalid_files_are_refused(importer, tmp_path, content):
    """Malformed files are counted as invalid."""
    (tmp_path / 'bad-meta.json').write_text(content, encoding='utf-8')

    result = importer.invoke('import', str(tmp_path), '--dry-run')

    assert result.exit_code == 1, result.output
    assert '0 valid, 1 invalid' in result.output


def test_skip_invalid_imports_the_valid_files(admin, importer, known_device, tmp_path):
    """ "--skip-invalid" imports the rest and exits with an error."""
    write_meta(tmp_path, 'r1', canonical_device=known_device)
    write_meta(tmp_path, 'no-credential')
    activate(admin, importer, tmp_path, '--skip-invalid')
    run = admin.run('discoveries', 'create')

    result = importer.invoke('import', str(tmp_path), '--skip-invalid')

    assert result.exit_code == 1, result.output
    assert '1 invalid file(s) skipped' in result.output
    assert admin.run('discoveries', 'get', run['id'])['status'] == 'completed'


def test_invalid_file_contacts_nobody(admin, importer, known_device, tmp_path):
    """One invalid file stops the import before any request."""
    write_meta(tmp_path, 'r1', canonical_device=known_device)
    write_meta(tmp_path, 'no-credential')

    result = importer.invoke('import', str(tmp_path))

    assert result.exit_code == 1, result.output
    assert 'nothing imported' in result.output
    assert admin.run('collectors', 'list')['count'] == 0  # Not even registered


@pytest.mark.parametrize(('options', 'expected'), [((), 300.0), (('--timeout', '7'), 7.0)])
def test_timeout_can_be_chosen(importer, tmp_path, monkeypatch, options, expected):
    """Import waits longer unless --timeout is given."""
    write_meta(tmp_path, 'r1', canonical_device='x')
    seen = []
    original = Client.__init__

    def spy(self, *args, **kwargs):
        """Record the timeout of each client."""
        seen.append(kwargs.get('timeout'))
        original(self, *args, **kwargs)

    monkeypatch.setattr(Client, '__init__', spy)
    importer.invoke(*options, 'import', str(tmp_path))
    assert seen == [expected]


def test_job_left_open_is_reported(admin, importer, known_device, tmp_path, monkeypatch):
    """The user is told when the job cannot be closed."""
    write_meta(tmp_path, 'r1', canonical_device=known_device)
    activate(admin, importer, tmp_path)
    admin.run('discoveries', 'create')
    original = Client.call

    def failing_close(self, method, *args, **kwargs):
        """Fail the closing request."""
        if method == 'discovery_jobs_complete':
            raise click.ClickException('boom')
        return original(self, method, *args, **kwargs)

    monkeypatch.setattr(Client, 'call', failing_close)
    result = importer.invoke('import', str(tmp_path))

    assert result.exit_code == 1, result.output
    assert 'still open' in result.output


@pytest.mark.parametrize(
    ('signum', 'exit_code'),
    [(signal.SIGINT, 1), (signal.SIGHUP, 129), (signal.SIGTERM, 143)],
    ids=['sigint', 'sighup', 'sigterm'],
)
def test_interruption_closes_the_job(
    admin, importer, known_device, default_signals, tmp_path, monkeypatch, signum, exit_code
):
    """Signals cancel the job before exiting."""
    write_meta(tmp_path, 'r1', canonical_device=known_device)
    activate(admin, importer, tmp_path)
    run = admin.run('discoveries', 'create')
    original = Client.call

    def interrupted(self, method, *args, **kwargs):
        """Send the signal during a push."""
        if method == 'discovery_jobs_push_discovered_device':
            signal.raise_signal(signum)
        return original(self, method, *args, **kwargs)

    monkeypatch.setattr(Client, 'call', interrupted)
    result = importer.invoke('import', str(tmp_path))

    assert result.exit_code == exit_code, result.output
    assert admin.run('discoveries', 'get', run['id'])['status'] == 'cancelled'


@pytest.mark.parametrize('signum', [signal.SIGHUP, signal.SIGTERM], ids=['sighup', 'sigterm'])
def test_signal_while_closing_does_not_leave_the_job_open(
    admin, importer, known_device, default_signals, tmp_path, monkeypatch, signum
):
    """The closing request is not interrupted."""
    write_meta(tmp_path, 'r1', canonical_device=known_device)
    activate(admin, importer, tmp_path)
    run = admin.run('discoveries', 'create')
    original = Client.call

    def signalled(self, method, *args, **kwargs):
        """Send the signal during closing."""
        if method == 'discovery_jobs_complete':
            signal.raise_signal(signum)
        return original(self, method, *args, **kwargs)

    monkeypatch.setattr(Client, 'call', signalled)
    result = importer.invoke('import', str(tmp_path))

    assert result.exit_code == 0, result.output
    assert admin.run('discoveries', 'get', run['id'])['status'] == 'completed'


def test_job_without_any_data_is_failed(admin, importer, known_device, tmp_path):
    """A job with only logs is closed as failed."""
    write_meta(tmp_path, 'r1', canonical_device=known_device, raw_payload=None)
    activate(admin, importer, tmp_path)
    run = admin.run('discoveries', 'create')

    result = importer.invoke('import', str(tmp_path))

    assert result.exit_code == 0, result.output
    assert 'closed as failed' in result.output
    assert admin.run('discoveries', 'get', run['id'])['status'] == 'failed'


def test_discovery_cancelled_during_the_import(
    live_server, admin, importer, known_device, tmp_path, monkeypatch
):
    """A server side cancellation stops the import."""
    write_meta(tmp_path, 'r1', canonical_device=known_device)
    activate(admin, importer, tmp_path)
    run = admin.run('discoveries', 'create')
    original = Client.call

    def cancelled_first(self, method, *args, **kwargs):
        """Cancel the run before a push."""
        if method == 'discovery_jobs_push_discovered_device':
            with NetDocSyncClient(live_server.url, admin.token) as client:
                client.discoveries_cancel(run['id'])
        return original(self, method, *args, **kwargs)

    monkeypatch.setattr(Client, 'call', cancelled_first)
    result = importer.invoke('import', str(tmp_path))

    assert result.exit_code == 1, result.output
    assert 'cancelled on the server' in result.output
    assert admin.run('discoveries', 'get', run['id'])['status'] == 'cancelled'


def test_dry_run_of_valid_files_contacts_nobody(admin, importer, known_device, tmp_path):
    """ "--dry-run" only checks the files."""
    write_meta(tmp_path, 'r1', canonical_device=known_device)

    result = importer.invoke('import', str(tmp_path), '--dry-run')

    assert result.exit_code == 0, result.output
    assert '1 valid, 0 invalid' in result.output
    assert admin.run('collectors', 'list')['count'] == 0


def test_directory_without_metadata_files(importer, tmp_path):
    """An empty directory is a usage error."""
    result = importer.invoke('import', str(tmp_path))

    assert result.exit_code == 2, result.output
    assert 'No *-meta.json files found' in result.output


def test_import_to_an_unreachable_server(tmp_path):
    """The connection error exit code is kept."""
    write_meta(tmp_path, 'r1', canonical_device='x')

    result = Netdoc('http://127.0.0.1:9', 'token').invoke('import', str(tmp_path))

    assert result.exit_code == 6, result.output
