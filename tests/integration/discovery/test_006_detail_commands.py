"""Commands on a single object, not covered by the lifecycle tests."""

import pytest

from .test_004_discovery_workflow import discovery  # noqa: F401  (fixture)

UNKNOWN = '00000000-0000-0000-0000-000000000000'


@pytest.fixture
def ids(admin, discovery):  # noqa: F811
    """IDs of the objects produced by the discovery."""
    device = admin.run('devices', 'list')['results'][0]
    interfaces = admin.run('devices', 'interfaces-list', device['id'])['results']
    return {
        'device': device['id'],
        'canonical': device['canonical_device'],
        'interface': interfaces[0]['id'],
        'snapshot': admin.run('snapshots', 'latest')['id'],
    }


@pytest.mark.parametrize(
    ('resource', 'command', 'target'),
    [
        ('canonical-devices', 'history-list', 'canonical'),
        ('devices', 'aggregation-member-state-reports-list', 'device'),
        ('devices', 'cache-sources', 'device'),
        ('devices', 'ip-forwarding-sources-list', 'device'),
        ('devices', 'ipv6-sources', 'device'),
        ('devices', 'mtu-sources', 'device'),
        ('devices', 'multi-chassis-lag-forwarding-reports-list', 'device'),
        ('devices', 'routes-list', 'device'),
        ('endpoints', 'by-device-list', 'device'),
        ('interfaces', 'effective-l2-forwarding-reports-list', 'interface'),
        ('interfaces', 'ip-forwarding-sources-list', 'interface'),
        ('interfaces', 'mtu-sources', 'interface'),
        ('interfaces', 'multi-chassis-lag-forwarding-reports-list', 'interface'),
        ('interfaces', 'vlan-forwarding-reports-list', 'interface'),
    ],
)
def test_reports_of_an_object(admin, ids, resource, command, target):
    """The SDK models accept what the backend returns."""
    assert admin.run(resource, command, ids[target]) is not None


@pytest.mark.parametrize(
    'resource',
    [
        'arp-entries',
        'canonical-endpoints',
        'endpoints',
        'ip-addresses',
        'logs',
        'mac-entries',
        'routes',
        'vlans',
        'vrfs',
    ],
)
def test_unknown_object_is_not_found(admin, resource):
    """A missing object gives the "not found" exit code."""
    # This discovery produces no such object: only the request is verified
    admin.run(resource, 'get', UNKNOWN, exit_code=4)


@pytest.mark.parametrize(
    ('resource', 'command'),
    [('canonical-endpoints', 'history-list'), ('vrfs', 'ip-forwarding-sources-list')],
)
def test_reports_of_an_unknown_object(admin, resource, command):
    """Reports of a missing object are not found."""
    admin.run(resource, command, UNKNOWN, exit_code=4)


def test_device_from_canonical_device(admin, ids):
    """A device is found from its canonical device."""
    args = ('--canonical-device-id', ids['canonical'], '--snapshot-id', ids['snapshot'])
    assert admin.run('devices', 'from-canonical-device', *args)['id'] == ids['device']


def test_snapshot_update_and_delete(admin, ids):
    """A snapshot is relabelled and deleted."""
    assert admin.run('snapshots', 'update', ids['snapshot'], '--label', 'kept')['label'] == 'kept'
    admin.run('snapshots', 'delete', ids['snapshot'], '--yes')
    assert admin.run('snapshots', 'list')['count'] == 0
