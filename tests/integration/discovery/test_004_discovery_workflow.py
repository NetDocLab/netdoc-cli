"""Read back through the CLI the data produced by a complete discovery."""

import pytest

from netdoc_cli._generated_operations import OPERATIONS

from ..data import (
    PARSED_SHOW_INTERFACES,
    PARSED_SHOW_VERSION,
    RAW_SHOW_INTERFACES,
    RAW_SHOW_VERSION,
)


@pytest.fixture
def discovery(admin, collector):
    """Run one discovery, the SDK playing the collector."""
    site = admin.run('sites', 'create', '--name', 'test-site')
    canonical = admin.run(
        'canonical-devices',
        'create',
        '--label',
        'r1.example.com',
        '--discovery-mode',
        'netmiko:cisco:ios:ssh',
        '--is-discoverable',
        '--identifiers',
        '{"hostname": "r1"}',
        '--site',
        site['id'],
    )
    registered = collector.collectors_heartbeat(name='collector@host', version='0.1.0')
    admin.run('collectors', 'update', registered.id, '--is-active')
    run = admin.run('discoveries', 'create')

    job = collector.discovery_jobs_claim()
    collector.discovery_jobs_push_discovered_device(
        id=job.id,
        claim_token=job.claim_token,
        canonical_device=canonical['id'],
        idempotency_key=job.idempotency_key,
        raw_payload={
            'raw_outputs': {
                'show version': RAW_SHOW_VERSION,
                'show interfaces': RAW_SHOW_INTERFACES,
            },
            'parsed_outputs': {
                'show version': PARSED_SHOW_VERSION,
                'show interfaces': PARSED_SHOW_INTERFACES,
            },
        },
    )
    collector.discovery_jobs_complete(id=job.id, claim_token=job.claim_token, status='completed')
    return {'run': run['id'], 'job': job.id}


def test_run_is_completed(admin, discovery):
    assert admin.run('discoveries', 'get', discovery['run'])['status'] == 'completed'
    assert admin.run('discovery-jobs', 'logs-list', discovery['job'])['count'] == 1
    assert admin.run('snapshots', 'list')['count'] == 1
    admin.run('snapshots', 'latest')


@pytest.mark.xfail(
    strict=True,
    reason='Backend schema: snapshots pin/unpin are declared as returning TenantDetail',
)
@pytest.mark.parametrize('command', ['pin', 'unpin'])
def test_snapshot_pinning(admin, discovery, command):
    snapshot = admin.run('snapshots', 'latest')
    admin.run('snapshots', command, snapshot['id'])


@pytest.mark.xfail(
    strict=True,
    reason='Backend schema: snapshots stats is declared as returning SnapshotDetail',
)
def test_snapshot_stats(admin, discovery):
    snapshot = admin.run('snapshots', 'latest')
    admin.run('snapshots', 'stats', snapshot['id'])


def test_devices_and_interfaces(admin, discovery):
    devices = admin.run('devices', 'list')
    assert devices['count'] == 1
    device_id = devices['results'][0]['id']
    admin.run('devices', 'get', device_id)

    interfaces = admin.run('devices', 'interfaces-list', device_id)
    assert interfaces['count'] >= 1
    admin.run('interfaces', 'get', interfaces['results'][0]['id'])


# Every list command which needs no argument
LIST_COMMANDS = [
    (op['resource'], op['command'])
    for op in OPERATIONS
    if op['method'] == 'GET'
    and op['command'].endswith('list')
    and not op['path_params']
    and not any(param.get('required') for param in op['query_params'])
    and op['resource'] != 'tenants'  # Superusers only, tested above
]


_MISSING_Q = pytest.mark.xfail(
    strict=True, reason='Backend schema: the required "q" parameter is not declared'
)


@pytest.mark.parametrize(
    ('resource', 'command'),
    [
        pytest.param(*entry, marks=_MISSING_Q) if entry == ('endpoints', 'search-list') else entry
        for entry in LIST_COMMANDS
    ],
)
def test_every_list_command(admin, discovery, resource, command):
    """The SDK models accept what the backend really returns, items included."""
    data = admin.run(resource, command)

    items = data.get('results', []) if isinstance(data, dict) else data
    has_get = any(op['resource'] == resource and op['command'] == 'get' for op in OPERATIONS)
    if command == 'list' and has_get and items and 'id' in items[0]:
        admin.run(resource, 'get', str(items[0]['id']))
