"""Site commands."""


def test_site_lifecycle(admin):
    """A site is created, updated and deleted."""
    site = admin.run('sites', 'create', '--name', 'test-site', '--city', 'Padova')
    assert admin.run('sites', 'get', site['id'])['city'] == 'Padova'
    admin.run('sites', 'update', site['id'], '--name', 'test-new-site')
    assert admin.run('sites', 'get', site['id'])['name'] == 'test-new-site'
    assert admin.run('sites', 'child-sites-list', site['id'])['count'] == 0
    result = admin.invoke('sites', 'delete', site['id'], '--yes')
    assert (result.exit_code, result.stdout) == (0, '')  # Nothing that could break a script
    admin.run('sites', 'get', site['id'], exit_code=4)


def test_invalid_payload(admin):
    """A validation error changes nothing."""
    before = admin.run('sites', 'list')['count']
    result = admin.invoke('-o', 'json', 'sites', 'create', '--data', '{"name": ""}')
    assert (result.exit_code, result.stdout) == (5, ''), result.output
    assert admin.run('sites', 'list')['count'] == before


def test_table_output(admin):
    """The default output is a table."""
    admin.run('sites', 'create', '--name', 'test-site')
    result = admin.invoke('sites', 'list')
    assert result.exit_code == 0, result.output
    assert 'site_type' in result.stdout
    assert 'test-site' in result.stdout
