def test_site_lifecycle(admin):
    site = admin.run('sites', 'create', '--name', 'test-site', '--city', 'Padova')
    assert admin.run('sites', 'get', site['id'])['city'] == 'Padova'
    admin.run('sites', 'update', site['id'], '--name', 'test-new-site')
    assert admin.run('sites', 'get', site['id'])['name'] == 'test-new-site'
    admin.run('sites', 'child-sites-list', site['id'])
    admin.run('sites', 'delete', site['id'], '--yes')
    admin.run('sites', 'get', site['id'], exit_code=4)


def test_invalid_payload(admin):
    admin.run('sites', 'create', '--data', '{"name": ""}', exit_code=5)


def test_table_output(admin):
    admin.run('sites', 'create', '--name', 'test-site')
    result = admin.invoke('sites', 'list')
    assert result.exit_code == 0, result.output
    assert 'site_type' in result.stdout
    assert 'test-site' in result.stdout
