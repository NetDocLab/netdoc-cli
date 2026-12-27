"""Settings shared by all commands, kept for the whole interactive session."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import Any
from uuid import UUID

import click

from netdoc_cli.client import EXIT_NOT_FOUND, ApiError, Client, login


def _is_uuid(value: str) -> bool:
    """Tell whether the value is a UUID."""
    try:
        UUID(value)
    except ValueError:
        return False
    return True


@dataclass
class State:
    """Connection, tenant and output settings of the running CLI."""

    url: str | None = None
    token: str | None = None  # Token in use
    username: str | None = None  # Used to obtain a token when there is none
    password: str | None = None
    api_key: str | None = None  # Token given by option, variable or configuration file
    timeout: float | None = None
    tenant: str | None = None  # ID or name of the impersonated tenant
    tenant_name: str | None = None  # Known once the tenant has been looked up
    output: str = 'table'
    insecure: bool = False
    no_color: bool = False
    transport: Any = None  # Used by tests

    def options(self, **overrides: Any) -> dict[str, Any]:
        """Keyword arguments shared by every SDK client."""
        options = {'verify': not self.insecure, 'transport': self.transport}
        if self.timeout is not None:
            options['timeout'] = self.timeout
        return {**options, **overrides}

    def require_url(self) -> str:
        """Return the server URL, failing if there is none."""
        if not self.url:
            raise click.UsageError(
                'No server URL: use --url, NETDOC_URL, --config or "netdoc login"'
            )
        return self.url

    def authenticate(self) -> None:
        """Obtain a token from username and password, unless there is one already."""
        if self.token or not self.username:
            return
        url = self.require_url()
        password = self.password
        if not password:
            if not sys.stdin.isatty():
                raise click.UsageError('No password: use --password or NETDOC_PASSWORD')
            password = click.prompt(f'Password for {self.username}', hide_input=True, err=True)
        self.token = login(url, self.username, password, **self.options())

    def client(self) -> Client:
        """Return a client acting on the selected tenant, if any."""
        # IDs are verified too: global endpoints silently ignore an unknown one
        if self.tenant and self.tenant_name is None:
            self.select_tenant(self.tenant)
        return self._client(self.tenant)

    def select_tenant(self, value: str) -> None:
        """Impersonate a tenant given by name or ID (superusers only).

        The lookup is done without X-Tenant-ID, and the state changes only if
        the tenant exists and is active: the backend ignores any other value.
        """
        with self._client(None) as client:
            if _is_uuid(value):
                tenant = client.call('tenants_get', value)
            else:
                # The API filter may match partially: require the exact name
                found = client.get_all('tenants_list', name=value)['results']
                tenant = next((item for item in found if item['name'] == value), None)
        if tenant is None:
            raise ApiError(f'Tenant not found: {value}', EXIT_NOT_FOUND)
        if tenant.get('is_active') is False:
            raise ApiError(f'Tenant is not active: {value}')
        self.tenant, self.tenant_name = str(tenant['id']), tenant['name']

    def tenant_names(self) -> list[str]:
        """Names of the active tenants (superusers only), used for completion."""
        with self._client(None) as client:
            tenants = client.get_all('tenants_list')['results']
        return sorted(item['name'] for item in tenants if item.get('is_active') is not False)

    def clear_tenant(self) -> None:
        """Stop impersonating."""
        self.tenant = self.tenant_name = None

    def _client(self, tenant: str | None) -> Client:
        """Return an authenticated client, acting on the given tenant."""
        url = self.require_url()
        self.authenticate()
        return Client(url, self.token, **self.options(tenant_id=tenant))
