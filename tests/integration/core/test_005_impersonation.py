"""The --tenant option."""


def test_superuser_impersonates_a_tenant(superuser, admin):
    """The tenant can be given by name or ID."""
    admin.run('sites', 'create', '--name', 'test-site')

    for value in ('conftest-tenant', admin.run('tenants', 'current')['id']):
        sites = superuser.run('--tenant', value, 'sites', 'list')
        assert 'test-site' in [site['name'] for site in sites['results']]


def test_superuser_needs_a_tenant(superuser):
    """Tenant data is refused without impersonation."""
    superuser.run('sites', 'list', exit_code=3)


def test_unknown_or_inactive_tenant(superuser):
    """Only an existing and active tenant is accepted."""
    superuser.run('--tenant', 'nope', 'sites', 'list', exit_code=4)
    superuser.run('tenants', 'create', '--name', 'disabled', '--no-is-active')
    superuser.run('--tenant', 'disabled', 'sites', 'list', exit_code=1)


def test_regular_users_cannot_impersonate(admin):
    """The option is reserved to superusers."""
    tenant_id = admin.run('tenants', 'current')['id']
    admin.run('--tenant', tenant_id, 'sites', 'list', exit_code=3)
