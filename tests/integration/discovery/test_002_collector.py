"""Collector commands."""


def test_collector(admin, collector):
    """A registered collector is listed, enabled and deleted."""
    registered = collector.collectors_heartbeat(name='collector@host', version='0.1.0')

    assert admin.run('collectors', 'list')['count'] == 1
    assert admin.run('collectors', 'get', registered.id)['name'] == 'collector@host'
    assert admin.run('collectors', 'update', registered.id, '--is-active')['is_active']
    admin.run('collectors', 'delete', registered.id, '--yes')
    assert admin.run('collectors', 'list')['count'] == 0
