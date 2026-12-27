"""Credential commands."""


def test_credential_lifecycle(admin):
    """The password is prompted and never returned."""
    credential = admin.run(
        'credentials',
        'create',
        '--label',
        'test-credential',
        '--username',
        'admin',
        '--ask-password',
        input='device-password\n',
    )
    assert 'device-password' not in str(credential)
    assert admin.run('credentials', 'list')['count'] == 1
    assert admin.run('credentials', 'get', credential['id'])['label'] == 'test-credential'
    admin.run('credentials', 'update', credential['id'], '--label', 'new-label')
    assert admin.run('credentials', 'get', credential['id'])['label'] == 'new-label'
    admin.run('credentials', 'delete', credential['id'], '--yes')
    assert admin.run('credentials', 'list')['count'] == 0
