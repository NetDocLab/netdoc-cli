"""List filters and pagination."""

import pytest


@pytest.mark.parametrize(
    ('option', 'value', 'expected'),
    [
        ('--name', 'test-tenant-01', 1),
        ('--name-in', 'test-tenant', 2),
        ('--name', 'nonexistent', 0),
        ('--name-in', 'nonexistent', 0),
    ],
)
def test_filters(superuser, option, value, expected):
    """Query options filter the results."""
    for name in ('test-tenant-01', 'test-tenant-02', 'test-03'):
        superuser.run('tenants', 'create', '--name', name)
    assert superuser.run('tenants', 'list', option, value)['count'] == expected


def test_all_pages(admin):
    """ "--all" collects every page."""
    for number in range(3):
        admin.run('sites', 'create', '--name', f'site-{number}')
    first = admin.run('sites', 'list', '--page-size', '1')
    everything = admin.run('sites', 'list', '--page-size', '1', '--all')
    assert len(first['results']) == 1
    assert len(everything['results']) == everything['count']
