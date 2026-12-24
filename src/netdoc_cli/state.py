"""Settings shared by all commands, kept for the whole interactive session."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import click

from netdoc_cli.client import Client


@dataclass
class State:
    url: str | None = None
    token: str | None = None
    tenant: str | None = None
    output: str = 'table'
    insecure: bool = False
    no_color: bool = False
    transport: Any = None  # Used by tests

    def client(self) -> Client:
        if not self.url:
            raise click.UsageError('No server URL: use "netdoc login" or set NETDOC_URL')
        return Client(
            self.url,
            self.token,
            tenant_id=self.tenant,
            verify=not self.insecure,
            transport=self.transport,
        )
