"""What each role can do, and that a refused command changes nothing."""

import pytest

SITE = ('sites', 'create', '--name', 'new-site')
USER = ('users', 'create', '--username', 'new-user')


@pytest.mark.parametrize(
    ('role', 'args', 'exit_code'),
    [
        ('viewer', ('sites', 'list'), 0),
        ('viewer', SITE, 3),
        ('viewer', ('credentials', 'list'), 3),
        ('viewer', ('discoveries', 'create'), 3),
        ('viewer', ('audit-logs', 'list'), 3),
        ('viewer', ('logs', 'list'), 3),
        ('operator', SITE, 0),
        ('operator', ('credentials', 'list'), 0),
        ('operator', ('logs', 'list'), 0),
        ('operator', USER, 3),
        ('operator', ('audit-logs', 'list'), 3),
        ('importer', ('users', 'current'), 0),
        ('importer', ('sites', 'list'), 3),
        ('importer', ('devices', 'list'), 3),
    ],
)
def test_role_permissions(request, admin, role, args, exit_code):
    """Each role can run only its commands."""
    user = request.getfixturevalue(role)
    users = admin.run('users', 'list')['count']
    sites = admin.run('sites', 'list')['count']  # The tenant has a root site already

    user.run(*args, input='test-password\n', exit_code=exit_code)

    assert admin.run('users', 'list')['count'] == users
    created = args == SITE and exit_code == 0
    assert admin.run('sites', 'list')['count'] == sites + created
    assert admin.run('discoveries', 'list')['count'] == 0


@pytest.mark.parametrize('role', ['viewer', 'importer'])
def test_refused_delete_keeps_the_data(request, admin, role):
    """A refused delete leaves the object."""
    site = admin.run('sites', 'create', '--name', 'test-site')

    request.getfixturevalue(role).run('sites', 'delete', site['id'], '--yes', exit_code=3)

    assert admin.run('sites', 'get', site['id'])['name'] == 'test-site'
