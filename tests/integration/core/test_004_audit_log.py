"""Audit log commands."""


def test_audit_log(admin):
    """Changes are listed and each entry can be read."""
    admin.run('users', 'create', '--username', 'test-user', input='test-password\n')
    logs = admin.run('audit-logs', 'list')
    assert logs['count'] >= 1
    for entry in logs['results']:
        admin.run('audit-logs', 'get', entry['id'])
