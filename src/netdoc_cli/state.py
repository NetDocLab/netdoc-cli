"""Settings shared by all commands, kept for the whole interactive session."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from uuid import UUID

import click

from netdoc_cli.client import EXIT_NOT_FOUND, ApiError, Client


def _is_uuid(value: str) -> bool:
    try:
        UUID(value)
    except ValueError:
        return False
    return True


@dataclass
class State:
    url: str | None = None
    token: str | None = None
    tenant: str | None = None  # ID or name of the impersonated tenant
    tenant_name: str | None = None  # Known once the tenant has been looked up
    output: str = 'table'
    insecure: bool = False
    no_color: bool = False
    transport: Any = None  # Used by tests

    def client(self) -> Client:
        """Return a client acting on the selected tenant, if any."""
        if self.tenant and not _is_uuid(self.tenant):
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
        self.tenant = self.tenant_name = None

    def _client(self, tenant: str | None) -> Client:
        if not self.url:
            raise click.UsageError('No server URL: use "netdoc login" or set NETDOC_URL')
        return Client(
            self.url,
            self.token,
            tenant_id=tenant,
            verify=not self.insecure,
            transport=self.transport,
        )
