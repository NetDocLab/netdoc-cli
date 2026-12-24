"""Default table columns per command. Override at runtime with --columns."""

COLUMNS: dict[tuple[str, str], list[str]] = {
    ('devices', 'list'): ['id', 'hostname', 'vendor', 'platform', 'software_version'],
    ('sites', 'list'): ['id', 'name', 'site_type', 'city', 'country'],
    ('snapshots', 'list'): ['id', 'label', 'status', 'pinned', 'device_count', 'created_at'],
    ('credentials', 'list'): ['id', 'label', 'username', 'verify_cert'],
}
