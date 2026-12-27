"""Discovery and schedule commands."""


def test_discovery_run(admin, active_collector):
    """A discovery creates a job and can be cancelled."""
    run = admin.run('discoveries', 'create')
    assert admin.run('discoveries', 'list')['count'] == 1
    assert admin.run('discoveries', 'get', run['id'])['id'] == run['id']
    assert admin.run('discoveries', 'jobs-list', run['id'])['count'] == 1
    admin.run('discoveries', 'cancel', run['id'])
    assert admin.run('discoveries', 'get', run['id'])['status'] == 'cancelled'


def test_discovery_schedule(admin):
    """A schedule is created, disabled and deleted."""
    schedule = admin.run(
        'discovery-schedules', 'create', '--name', 'nightly', '--daily-time', '02:00'
    )
    assert admin.run('discovery-schedules', 'list')['count'] == 1
    assert admin.run('discovery-schedules', 'get', schedule['id'])['name'] == 'nightly'
    updated = admin.run('discovery-schedules', 'update', schedule['id'], '--no-enabled')
    assert updated['enabled'] is False
    admin.run('discovery-schedules', 'delete', schedule['id'], '--yes')
    assert admin.run('discovery-schedules', 'list')['count'] == 0
