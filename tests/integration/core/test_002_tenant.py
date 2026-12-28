"""Tenant commands."""


def test_tenant_lifecycle(superuser):
    """A superuser creates, reads and deletes a tenant."""
    created = superuser.run('tenants', 'create', '--name', 'test-tenant', '--max-snapshots', '3')
    assert superuser.run('tenants', 'list')['count'] == 1
    assert superuser.run('tenants', 'get', created['id'])['name'] == 'test-tenant'
    # The backend also accepts the name as identifier
    assert superuser.run('tenants', 'get', 'test-tenant')['id'] == created['id']

    # Only inactive tenants can be deleted
    superuser.run('tenants', 'update', created['id'], '--no-is-active')
    superuser.run('tenants', 'delete', created['id'], '--yes')
    assert superuser.run('tenants', 'list')['count'] == 0


def test_tenants_are_reserved_to_superusers(admin):
    """An admin sees only the current tenant."""
    admin.run('tenants', 'list', exit_code=3)
    assert admin.run('tenants', 'current')['name'] == 'conftest-tenant'
