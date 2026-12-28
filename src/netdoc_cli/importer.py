"""Import the snapshot saved locally by netdoc-collector (`*-meta.json` files).

Meant for isolated networks: the collector runs offline, the output directory is
moved to a host that can reach the backend, and then imported.

It does the same job as the collector: claim the job, push the devices and close
the job. It must run with the token of a collector user, and the discovery has to
be created beforehand by an admin or operator.
"""

from __future__ import annotations

import contextlib
import ipaddress
import json
import re
import signal
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

import click

from netdoc_cli import __version__
from netdoc_cli.client import Client
from netdoc_cli.output import safe_text

if TYPE_CHECKING:
    from collections.abc import Iterator

    from netdoc_cli.state import State

META_SUFFIX = '-meta.json'
# Same format used by the collector to name snapshot directories
_SNAPSHOT_DIR = re.compile(r'\d{8}-\d{6}')
# Fields accepted by the backend: anything else is rejected or dropped
_LOG_FIELDS = (
    'level',
    'message',
    'context',
    'exception_type',
    'traceback',
    'module',
    'func_name',
    'line_no',
    'hostname',
    'process',
    'thread_name',
)
# Default timeout: pushing raw outputs is much slower than a regular API call
TIMEOUT = 300.0
# Signals asking the process to stop, not all available on Windows
_STOP_SIGNALS = [getattr(signal, name) for name in ('SIGTERM', 'SIGHUP') if hasattr(signal, name)]


@dataclass
class Device:
    """Payload of a single device, ready to be pushed."""

    name: str
    payload: dict[str, Any]


def find_meta_files(path: Path) -> list[Path]:
    """Return the metadata files of one snapshot.

    PATH is either a snapshot directory or the collector output directory: in the
    latter case only the most recent snapshot is used, so that a device is never
    imported twice.
    """
    if files := sorted(path.glob(f'*{META_SUFFIX}')):
        return files
    snapshots = sorted(
        (d for d in path.iterdir() if d.is_dir() and _SNAPSHOT_DIR.fullmatch(d.name)),
        reverse=True,
    )
    for snapshot in snapshots:
        if files := sorted(snapshot.glob(f'*{META_SUFFIX}')):
            return files
    raise click.UsageError(f'No *{META_SUFFIX} files found in {path}')


def _reject_constant(value: str) -> None:
    """Refuse NaN and Infinity, which Python would accept."""
    raise ValueError(f'{value} is not valid JSON')


def load_device(path: Path, credential: str | None = None) -> Device:
    """Build the push payload from a metadata file, raising ValueError if invalid."""
    meta = json.loads(path.read_text(encoding='utf-8'), parse_constant=_reject_constant)
    if not isinstance(meta, dict):
        raise ValueError('expected a JSON object')
    if not isinstance(meta.get('raw_payload'), dict | None):
        raise ValueError('"raw_payload" must be an object or null')
    logs = meta.get('logs') or []
    if not isinstance(logs, list) or not all(isinstance(log, dict) for log in logs):
        raise ValueError('"logs" must be a list of objects')

    payload: dict[str, Any] = {
        'raw_payload': meta.get('raw_payload'),
        'logs': [
            {key: log[key] for key in _LOG_FIELDS if key in log}
            for log in logs
            if log.get('message')
        ],
    }
    if meta.get('canonical_device'):
        # Known device: the backend already has address, mode and credential
        payload['canonical_device'] = meta['canonical_device']
    else:
        values = {
            'discovery_mode': meta.get('discovery_mode'),
            'discovery_address': meta.get('discovery_address'),
            'credential': meta.get('credential') or credential,
        }
        if missing := [key for key, value in values.items() if not value]:
            hint = ' (see --credential)' if 'credential' in missing else ''
            raise ValueError(f'missing {", ".join(missing)}{hint}')
        # The backend accepts IP addresses only
        ipaddress.ip_address(str(values['discovery_address']))
        payload.update(values)

    return Device(str(meta.get('name') or path.name.removesuffix(META_SUFFIX)), payload)


def _claim_job(collector: Client, name: str) -> dict[str, Any]:
    """Send a heartbeat, as the backend requires, and claim the next queued job."""
    info = collector.call('collectors_heartbeat', data={'name': name, 'version': __version__})
    if not info.get('is_active'):
        raise click.ClickException(
            f'Collector "{safe_text(info["name"])}" (ID {safe_text(info["id"])}) is not active'
        )
    job = collector.call('discovery_jobs_claim')
    if not job:
        raise click.ClickException('No job to claim: create a discovery first')
    return job


def _ignore_stop_signals() -> None:
    """Ignore the signals asking the process to stop."""
    for signum in _STOP_SIGNALS:
        signal.signal(signum, signal.SIG_IGN)


@contextlib.contextmanager
def _exit_on_signals() -> Iterator[None]:
    """Turn SIGTERM and SIGHUP into an exit, so that the claimed job gets closed."""
    # Signals ignored by the caller, as with nohup, stay ignored
    signals = [signum for signum in _STOP_SIGNALS if signal.getsignal(signum) != signal.SIG_IGN]

    def terminate(signum: int, _frame: object) -> None:
        """Exit with the conventional code of the signal."""
        _ignore_stop_signals()  # A second signal must not interrupt the closing request
        sys.exit(128 + signum)

    previous = {signum: signal.signal(signum, terminate) for signum in signals}
    try:
        yield
    finally:
        for signum, handler in previous.items():
            signal.signal(signum, handler)


def _push(collector: Client, job: dict[str, Any], devices: list[Device]) -> None:
    """Push all devices and close the job, whatever happens."""
    claim = {'id': job['id'], 'claim_token': job['claim_token']}
    pushed = with_data = 0
    status = 'failed'
    try:
        click.echo(f'Claimed job {job["id"]} of discovery {job["run"]}', err=True)
        for index, device in enumerate(devices, start=1):
            prefix = f'[{index}/{len(devices)}] {safe_text(device.name)}'
            data = {**device.payload, 'idempotency_key': job['idempotency_key']}
            try:
                response = collector.call(
                    'discovery_jobs_push_discovered_device', **claim, data=data
                )
            except click.ClickException as exc:
                click.echo(f'{prefix}: {safe_text(exc.message)}', err=True)
                continue
            pushed += 1
            has_data = bool(device.payload['raw_payload'])
            with_data += has_data
            click.echo(f'{prefix}: {"OK" if has_data else "OK (logs only)"}', err=True)
            if response.get('status') == 'cancelling':
                status = 'cancelled'
                raise click.ClickException('The discovery has been cancelled on the server')
        status = 'completed' if with_data else 'failed'
    except (KeyboardInterrupt, click.Abort, SystemExit):
        status = 'cancelled'
        raise
    finally:
        # Not even the first signal must interrupt it. Ctrl-C still can, if the server hangs.
        _ignore_stop_signals()
        try:
            collector.call('discovery_jobs_complete', **claim, data={'status': status, 'logs': []})
        except BaseException:  # Also an interruption leaves the job open
            click.echo(f'Job {job["id"]} could not be closed: it is still open', err=True)
            raise
        click.echo(f'Job {job["id"]} closed as {status}', err=True)

    if pushed < len(devices):
        raise click.ClickException(
            f'{len(devices) - pushed} of {len(devices)} devices not imported'
        )


@click.command('import')
@click.argument('path', type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option('--collector-name', default='netdoc-cli-import', show_default=True)
@click.option('--credential', help='Credential ID for new devices whose metadata has none')
@click.option('--skip-invalid', is_flag=True, help='Import the valid files and skip the others')
@click.option('--dry-run', is_flag=True, help='Only check the files, do not contact the server')
@click.pass_obj
def import_snapshot(
    state: State,
    path: Path,
    collector_name: str,
    credential: str | None,
    skip_invalid: bool,
    dry_run: bool,
) -> None:
    """Import a snapshot saved by netdoc-collector in PATH.

    Requires the token of a collector user and a queued discovery job.
    """
    files = find_meta_files(path)
    click.echo(f'Found {len(files)} device(s) in {files[0].parent}', err=True)

    # Check every file before creating anything on the server
    devices: list[Device] = []
    for file in files:
        try:
            devices.append(load_device(file, credential))
        except (OSError, ValueError, TypeError, RecursionError) as exc:
            click.echo(f'{safe_text(file.name)}: {safe_text(exc)}', err=True)
    invalid = len(files) - len(devices)
    if invalid and not (skip_invalid or dry_run):
        raise click.ClickException(f'{invalid} invalid file(s), nothing imported')
    if dry_run:
        click.echo(f'{len(devices)} valid, {invalid} invalid', err=True)
        if invalid:
            click.get_current_context().exit(1)
        return
    if not devices:
        raise click.ClickException('Nothing to import')

    url = state.require_url()
    state.authenticate()
    # No tenant header: a collector always works on its own tenant
    timeout = state.timeout or TIMEOUT
    with (
        Client(url, state.token, **state.options(timeout=timeout)) as collector,
        _exit_on_signals(),
    ):
        _push(collector, _claim_job(collector, collector_name), devices)

    if invalid:
        raise click.ClickException(f'{invalid} invalid file(s) skipped')
