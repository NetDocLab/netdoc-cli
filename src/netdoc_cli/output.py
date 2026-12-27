"""Render API responses as tables (tabulate) or JSON (optionally colored)."""

from __future__ import annotations

import json
import os
import re
import sys
from typing import Any

import click
from pygments import highlight
from pygments.formatters import TerminalFormatter
from pygments.lexers import JsonLexer
from tabulate import tabulate

MAX_CELL = 60
MAX_COLUMNS = 8
# Data collected from network devices must not be able to drive the terminal
_CONTROL_CHARS = re.compile(r'[\x00-\x1f\x7f-\x9f]')


def use_color(no_color: bool) -> bool:
    """Color only on a terminal, unless disabled by option or NO_COLOR."""
    return not no_color and 'NO_COLOR' not in os.environ and sys.stdout.isatty()


def safe_text(value: object) -> str:
    """Return the value as text with no control characters."""
    return _CONTROL_CHARS.sub(' ', str(value))


def _cell(value: Any, width: int | None = MAX_CELL) -> str:
    """Format one value as a table cell, truncated to the width."""
    if value is None:
        return '-'
    if isinstance(value, bool):
        return 'yes' if value else 'no'
    if isinstance(value, dict | list):
        value = json.dumps(value, ensure_ascii=False)
    text = safe_text(value)
    if width and len(text) > width:
        return text[: width - 3] + '...'
    return text


def _table(rows: list[Any], columns: list[str] | None) -> str:
    """Format a list as a table, choosing the columns if not given."""
    if not rows:
        return 'No results'
    if not all(isinstance(row, dict) for row in rows):
        return tabulate([[_cell(row)] for row in rows], tablefmt='simple', disable_numparse=True)
    if not columns:
        # Prefer scalar fields, nested structures are unreadable in a table
        columns = [key for key, value in rows[0].items() if not isinstance(value, dict | list)][
            :MAX_COLUMNS
        ]
    return tabulate(
        [[_cell(row.get(column)) for column in columns] for row in rows],
        headers=columns,
        tablefmt='simple',
        disable_numparse=True,
    )


def render(
    data: Any,
    fmt: str = 'table',
    *,
    columns: list[str] | None = None,
    color: bool = False,
) -> None:
    """Print the data as JSON or as a table."""
    if fmt == 'json':
        text = json.dumps(data, indent=2, ensure_ascii=False)
        # json.dumps leaves DEL and C1 characters as they are: they can drive the terminal
        text = re.sub(r'[\x7f-\x9f]', lambda match: f'\\u{ord(match[0]):04x}', text)
        if color:
            text = highlight(text, JsonLexer(), TerminalFormatter()).rstrip('\n')
        click.echo(text, color=color)
        return

    if isinstance(data, dict) and isinstance(data.get('results'), list):
        click.echo(_table(data['results'], columns))
        total = data.get('count', len(data['results']))
        click.echo(f'\n{len(data["results"])} of {total}', err=True)
    elif isinstance(data, list):
        click.echo(_table(data, columns))
    elif isinstance(data, dict):
        keys = columns or list(data)
        rows = [[key, _cell(data.get(key), width=None)] for key in keys]
        click.echo(tabulate(rows, tablefmt='simple', disable_numparse=True))
    else:
        click.echo(_cell(data, width=None))
