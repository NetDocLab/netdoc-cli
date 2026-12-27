"""Connection settings and the token saved by "netdoc login".

Settings come from, in order of priority: command line options, environment
variables, a netdoc-collector configuration file (only when given) and the saved
token.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import click
import yaml

# Settings of the "backend" section, each with a NETDOC_<NAME> environment variable
SETTING_NAMES = ('url', 'token', 'username', 'password', 'insecure', 'timeout')
MAX_TIMEOUT = 86400  # One day: much larger values overflow the socket timeout


@dataclass
class Settings:
    """Connection settings, merged from all the sources."""

    url: str | None = None
    token: str | None = None  # API key given explicitly, or saved by "login"
    username: str | None = None
    password: str | None = None
    insecure: bool = False
    timeout: float | None = None
    saved_token: bool = False  # The token comes from "netdoc login"


def from_env() -> dict[str, str]:
    """Return the settings given by NETDOC_* variables."""
    names = {key: f'NETDOC_{key.upper()}' for key in SETTING_NAMES}
    return {key: os.environ[name] for key, name in names.items() if os.environ.get(name)}


def from_file(path: str | None) -> dict[str, Any]:
    """Read the "backend" section of a netdoc-collector configuration file.

    Only an explicit path is read: a file picked up from the current directory
    could send the credentials to another server.
    """
    if not path:
        return {}
    file = Path(path)
    try:
        data = yaml.safe_load(file.read_text(encoding='utf-8')) or {}
        backend = (data.get('backend') or {}) if isinstance(data, dict) else None
        if not isinstance(backend, dict):
            raise ValueError('"backend" must be a mapping')
    except (OSError, ValueError, yaml.YAMLError) as exc:
        # YAML errors quote the offending line, which may hold a password
        reason = 'invalid YAML' if isinstance(exc, yaml.YAMLError) else str(exc)
        raise click.UsageError(f'Cannot read {file}: {reason}') from None
    return {key: backend[key] for key in SETTING_NAMES if backend.get(key) not in (None, '')}


def _first(layers: tuple[dict, ...], key: str) -> Any:
    """Return the first non empty value of a setting, by priority."""
    return next((layer[key] for layer in layers if layer.get(key) not in (None, '')), None)


def _is_true(value: Any) -> bool:
    """Read a boolean written as text in a variable or file."""
    return str(value).strip().lower() in ('1', 'true', 'yes', 'on')


def parse_timeout(value: Any) -> float | None:
    """Return the request timeout in seconds, None if not given."""
    if value is None:
        return None
    try:
        timeout = float(value)
    except (TypeError, ValueError):
        timeout = 0.0
    if not 0 < timeout <= MAX_TIMEOUT:  # False for NaN too
        raise click.UsageError(f'Invalid timeout: {value}')
    return timeout


def resolve(options: dict[str, Any], path: str | None = None) -> Settings:
    """Merge command line options, environment, configuration file and saved login.

    The credentials are taken from the first source providing any: in the same
    source an API key wins over username and password.
    """
    options = {k: v for k, v in options.items() if v is not None and v is not False and v != ''}
    layers = (options, from_env(), from_file(path))
    saved = load()

    timeout = parse_timeout(_first(layers, 'timeout'))
    url = _first(layers, 'url') or saved.get('url')
    settings = Settings(
        url=str(url) if url else None,
        insecure=_is_true(_first(layers, 'insecure')),
        timeout=timeout,
    )

    for layer in layers:
        if layer.get('token'):
            settings.token = str(layer['token'])
            return settings
        if layer.get('username') or layer.get('password'):
            username = _first(layers, 'username')
            if username is None:
                raise click.UsageError('A password was given without a username')
            settings.username = str(username)
            # Never use a password written next to a different username
            password = _first(
                tuple(item for item in layers if item.get('username') in (None, username)),
                'password',
            )
            settings.password = None if password is None else str(password)
            return settings

    # Never send the saved token to a different server
    saved_url = str(saved.get('url', '')).rstrip('/')
    if saved.get('token') and settings.url and settings.url.rstrip('/') == saved_url:
        settings.token, settings.saved_token = saved['token'], True
    return settings


def config_dir() -> Path:
    """Return the directory of the saved login and history."""
    base = os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config'
    return Path(base) / 'netdoc'


def saved_at() -> int | None:
    """When the saved login was last written, to detect "login" and "logout"."""
    try:
        return (config_dir() / 'config.json').stat().st_mtime_ns
    except OSError:
        return None


def load() -> dict[str, str]:
    """Return the URL and token saved by "netdoc login".

    A damaged file is reported and ignored, so that "login" can replace it.
    """
    path = config_dir() / 'config.json'
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(data, dict) or not all(isinstance(v, str) for v in data.values()):
            raise ValueError('unexpected content')
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        click.echo(f'Warning: {path} is damaged or unreadable, ignored', err=True)
        return {}
    return data


def save(data: dict[str, str]) -> Path:
    """Write the saved login and return the file path."""
    path = config_dir() / 'config.json'
    try:
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        # The file holds the token: never readable by other users
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, 'w', encoding='utf-8') as fh:
            if hasattr(os, 'fchmod'):  # Not available on Windows before Python 3.13
                os.fchmod(fh.fileno(), 0o600)
            json.dump(data, fh, indent=2)
    except OSError as exc:
        raise click.ClickException(f'Cannot write {path}: {exc.strerror}') from None
    return path
