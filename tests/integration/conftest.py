"""Fixtures for the integration tests: a live NetDoc backend and real database.

The CLI runs in process and talks HTTP to the pytest-django live server, so the
whole chain is exercised: command line, netdoc-sdk, API and database.

Requirements: the backend installed from ../netdoc, PostgreSQL and the same
environment variables used by the netdoc-sdk CI. Run with "make integration-test".
"""
# Django must be set up before the backend modules are imported
# ruff: noqa: E402

import json
import os
from pathlib import Path
from typing import Any

import django
import pytest
from dotenv import load_dotenv

load_dotenv()
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'netdoc.settings.test')
django.setup()
from apps.core.models import Tenant
from click.testing import CliRunner
from django.contrib.auth import get_user_model
from netdoc_sdk.client import NetDocSyncClient
from rest_framework.authtoken.models import Token

from netdoc_cli.main import cli

PASSWORD = '986629a7ca89202a3ef2ae1dd9d5fb37'


def pytest_collection_modifyitems(items):
    """The backend writes its application log on a second database ("logs")."""
    here = Path(__file__).parent
    for item in items:
        if here in item.path.parents:
            item.add_marker(pytest.mark.django_db(transaction=True, databases='__all__'))


@pytest.fixture(autouse=True)
def _isolated_cli(tmp_path, monkeypatch):
    """Never read or write the configuration of whoever runs the tests."""
    monkeypatch.setenv('XDG_CONFIG_HOME', str(tmp_path))
    monkeypatch.chdir(tmp_path)  # Never touch files of the working directory
    for name in [name for name in os.environ if name.startswith('NETDOC_')]:
        monkeypatch.delenv(name)


class Netdoc:
    """Run CLI commands against the live server as a given user."""

    def __init__(self, url: str, token: str | None = None) -> None:
        """Remember the server and the API key."""
        self.url = url
        self.token = token

    def invoke(self, *args: str, input: str | None = None):
        """Run a command and return the Click result."""
        options = ['--url', self.url]
        if self.token:
            options += ['--token', self.token]
        return CliRunner().invoke(cli, [*options, *args], input=input)

    def run(self, *args: str, input: str | None = None, exit_code: int = 0) -> Any:
        """Run a command with JSON output and return the decoded data."""
        result = self.invoke('-o', 'json', *args, input=input)
        assert result.exit_code == exit_code, f'{args}: {result.output}{result.exception!r}'
        if exit_code or not result.stdout.strip():
            return None
        # Prompts for secrets go to stderr: stdout holds only the JSON document
        return json.loads(result.stdout)


def _make_netdoc(live_server, username: str, **attributes: Any) -> Netdoc:
    """Create a user and return a CLI using its API key."""
    user = get_user_model().objects.create_user(username=username, password=PASSWORD, **attributes)
    token, _ = Token.objects.get_or_create(user=user)
    return Netdoc(live_server.url, token.key)


@pytest.fixture
def tenant(transactional_db):
    """The tenant of the role fixtures."""
    return Tenant.objects.create(name='conftest-tenant')


@pytest.fixture
def superuser(transactional_db, live_server):
    """CLI of a superuser, with no tenant."""
    return _make_netdoc(live_server, 'conftest-superuser', is_superuser=True)


@pytest.fixture
def admin(live_server, tenant):
    """CLI of a tenant admin."""
    return _make_netdoc(
        live_server,
        'conftest-admin',
        tenant=tenant,
        role='admin',
        email='admin@example.com',
    )


@pytest.fixture
def viewer(live_server, tenant):
    """CLI of a tenant viewer."""
    return _make_netdoc(
        live_server,
        'conftest-viewer',
        tenant=tenant,
        role='viewer',
        email='viewer@example.com',
    )


@pytest.fixture
def importer(live_server, tenant):
    """CLI acting with the token of a collector user, as needed by "import"."""
    return _make_netdoc(live_server, 'conftest-importer', tenant=tenant, role='collector')


@pytest.fixture
def collector(live_server, admin) -> NetDocSyncClient:
    """SDK client acting as a collector: the CLI has no collector commands."""
    admin.run(
        'users',
        'create',
        '--username',
        'conftest-collector',
        '--role',
        'collector',
        input=f'{PASSWORD}\n',
    )
    return NetDocSyncClient.from_credentials(
        base_url=live_server.url, username='conftest-collector', password=PASSWORD
    )


@pytest.fixture
def active_collector(admin, collector):
    """The SDK collector, registered and enabled: ready to receive jobs."""
    registered = collector.collectors_heartbeat(name='collector@host', version='0.1.0')
    admin.run('collectors', 'update', registered.id, '--is-active')
    return collector


@pytest.fixture
def operator(live_server, tenant):
    """CLI of a tenant operator."""
    return _make_netdoc(
        live_server,
        'conftest-operator',
        tenant=tenant,
        role='operator',
        email='operator@example.com',
    )
