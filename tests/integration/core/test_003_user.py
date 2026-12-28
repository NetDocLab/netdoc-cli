"""User commands."""


def test_user_lifecycle(admin):
    """An admin creates, updates and deletes a user."""
    # The password is prompted because it is required
    user = admin.run(
        'users',
        'create',
        '--username',
        'test-user',
        '--role',
        'admin',
        '--email',
        'first.last@example.com',
        input='test-password\n',
    )
    assert admin.run('users', 'list')['count'] == 2
    assert admin.run('users', 'get', user['id'])['username'] == 'test-user'
    assert admin.run('users', 'get', 'test-user')['id'] == user['id']

    updated = admin.run('users', 'update', user['id'], '--role', 'viewer', '--no-is-active')
    assert updated['role'] == 'viewer'
    assert updated['is_active'] is False

    admin.run('users', 'delete', user['id'], '--yes')
    assert admin.run('users', 'list')['count'] == 1


def test_delete_can_be_refused(admin):
    """Answering "no" to the confirmation deletes nothing."""
    result = admin.invoke('users', 'delete', 'conftest-admin', input='n\n')
    assert result.exit_code == 1
    assert admin.run('users', 'list')['count'] == 1


def test_viewer_cannot_create_users(viewer):
    """A viewer is not allowed to create users."""
    viewer.run('users', 'create', '--username', 'x', input='test-password\n', exit_code=3)


def test_current_user(admin):
    """A user can update its own profile."""
    updated = admin.run('users', 'current-update', '--first-name', 'First')
    assert updated['first_name'] == 'First'
    assert admin.run('users', 'current')['first_name'] == 'First'
