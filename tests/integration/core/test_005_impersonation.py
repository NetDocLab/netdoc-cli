def test_superuser_impersonates_a_tenant(superuser, admin):
    admin.run('sites', 'create', '--name', 'test-site')

    for value in ('conftest-tenant', admin.run('tenants', 'current')['id']):
        sites = superuser.run('--tenant', value, 'sites', 'list')
        assert 'test-site' in [site['name'] for site in sites['results']]


def test_superuser_needs_a_tenant(superuser):
    superuser.run('sites', 'list', exit_code=3)


def test_unknown_or_inactive_tenant(superuser):
    superuser.run('--tenant', 'nope', 'sites', 'list', exit_code=4)
    superuser.run('tenants', 'create', '--name', 'disabled', '--no-is-active')
    superuser.run('--tenant', 'disabled', 'sites', 'list', exit_code=1)


def test_regular_users_cannot_impersonate(admin):
    tenant_id = admin.run('tenants', 'current')['id']
    admin.run('--tenant', tenant_id, 'sites', 'list', exit_code=3)
