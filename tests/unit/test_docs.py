"""The documentation covers every hand written command and option."""

from pathlib import Path

import click

README = (Path(__file__).parents[2] / 'README.md').read_text(encoding='utf-8')


def test_readme_documents_hand_written_options():
    """Every hand written option appears in the README."""
    from netdoc_cli.main import cli

    commands: list[click.Command] = [cli, *(cli.commands[n] for n in ('login', 'logout', 'import'))]
    missing = [
        flag
        for command in commands
        for param in command.params
        if isinstance(param, click.Option)
        for flag in param.opts
        if f'`{flag}' not in README
    ]
    assert missing == []
