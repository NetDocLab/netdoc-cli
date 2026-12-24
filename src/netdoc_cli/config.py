"""Local configuration: server URL, API token and default tenant."""

from __future__ import annotations

import json
import os
from pathlib import Path


def config_dir() -> Path:
    base = os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config'
    return Path(base) / 'netdoc'


def load() -> dict[str, str]:
    try:
        return json.loads((config_dir() / 'config.json').read_text(encoding='utf-8'))
    except FileNotFoundError:
        return {}


def save(data: dict[str, str]) -> Path:
    path = config_dir() / 'config.json'
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    # The file holds the token: never readable by other users
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as fh:
        os.fchmod(fh.fileno(), 0o600)
        json.dump(data, fh, indent=2)
    return path
