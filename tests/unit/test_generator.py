"""Naming rules of the command generator."""

import pytest


@pytest.mark.parametrize(
    ('operation_id', 'resource', 'path', 'expected'),
    [
        ('devices_retrieve', 'devices', '/api/v1/devices/{id}/', 'get'),
        ('sites_create', 'sites', '/api/v1/sites/', 'create'),
        ('snapshots_pin_create', 'snapshots', '/api/v1/snapshots/{id}/pin/', 'pin'),
        ('routes_lookup_retrieve', 'routes', '/api/v1/routes/lookup/', 'lookup'),
        (
            'users_current_partial_update',
            'users',
            '/api/v1/users/current/',
            'current-update',
        ),
    ],
)
def test_command_name(operation_id, resource, path, expected):
    """Operation IDs become short command names."""
    from update_data import command_name

    assert command_name(operation_id, resource, path) == expected
