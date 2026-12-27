"""Canonical device commands."""


def test_canonical_device_lifecycle(admin):
    """A canonical device is created, updated and deleted."""
    site = admin.run('sites', 'create', '--name', 'test-site')
    device = admin.run(
        'canonical-devices',
        'create',
        '--label',
        'r1',
        '--identifiers',
        '{"hostname": "r1"}',
        '--site',
        site['id'],
    )
    assert admin.run('canonical-devices', 'list')['count'] == 1
    assert admin.run('canonical-devices', 'get', device['id'])['label'] == 'r1'
    updated = admin.run('canonical-devices', 'update', device['id'], '--label', 'r2')
    assert updated['label'] == 'r2'
    admin.run('canonical-devices', 'delete', device['id'], '--yes')
    assert admin.run('canonical-devices', 'list')['count'] == 0


def test_choice_can_be_cleared(admin):
    """ "null" empties a nullable choice."""
    args = ('canonical-devices', 'create', '--label', 'r1', '--identifiers', '{"hostname": "r1"}')
    device = admin.run(*args, '--icon', 'router')

    updated = admin.run('canonical-devices', 'update', device['id'], '--icon', 'null')

    assert updated['icon'] is None
