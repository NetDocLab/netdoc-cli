def test_audit_log(admin):
    admin.run('users', 'create', '--username', 'test-user', input='test-password\n')
    logs = admin.run('audit-logs', 'list')
    assert logs['count'] >= 1
    for entry in logs['results']:
        admin.run('audit-logs', 'get', entry['id'])
