def test_discovery_run(admin, collector):
    registered = collector.collectors_heartbeat(name='collector@host', version='0.1.0')
    admin.run('collectors', 'update', registered.id, '--is-active')

    run = admin.run('discoveries', 'create')
    assert admin.run('discoveries', 'list')['count'] == 1
    admin.run('discoveries', 'get', run['id'])
    admin.run('discoveries', 'jobs-list', run['id'])
    admin.run('discoveries', 'cancel', run['id'])


def test_discovery_schedule(admin):
    schedule = admin.run(
        'discovery-schedules', 'create', '--name', 'nightly', '--daily-time', '02:00'
    )
    assert admin.run('discovery-schedules', 'list')['count'] == 1
    admin.run('discovery-schedules', 'get', schedule['id'])
    admin.run('discovery-schedules', 'update', schedule['id'], '--no-enabled')
    admin.run('discovery-schedules', 'delete', schedule['id'], '--yes')
