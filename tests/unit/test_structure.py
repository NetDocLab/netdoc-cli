"""The command tree can be built from the generated metadata."""

from click.testing import CliRunner


def test_hand_written_commands():
    """Login, logout and import are registered."""
    from netdoc_cli.main import cli

    assert {'login', 'logout', 'import'} <= set(cli.commands)


def test_every_operation_is_a_command():
    """Each generated operation has its command."""
    from netdoc_cli._generated_operations import OPERATIONS
    from netdoc_cli.main import cli

    for operation in OPERATIONS:
        assert operation['command'] in cli.commands[operation['resource']].commands


def test_help():
    """The top level help works."""
    from netdoc_cli.main import cli

    result = CliRunner().invoke(cli, ['--help'])
    assert result.exit_code == 0, result.output


def test_every_command_has_a_help():
    """Every command and group prints its help."""
    from netdoc_cli.main import cli

    paths = [[name] for name in cli.commands]
    paths += [
        [n, sub] for n, group in cli.commands.items() for sub in getattr(group, 'commands', {})
    ]
    for path in paths:
        result = CliRunner().invoke(cli, [*path, '--help'])
        assert result.exit_code == 0, f'{path}: {result.output}'


def test_version():
    """ "--version" shows the package version."""
    from netdoc_cli import __version__
    from netdoc_cli.main import cli

    result = CliRunner().invoke(cli, ['--version'])

    assert __version__ in result.output


def test_no_shell_without_a_terminal():
    """Without a terminal the help is printed instead."""
    from netdoc_cli.main import cli

    result = CliRunner().invoke(cli, [])

    assert result.exit_code == 0, result.output
    assert 'Usage:' in result.output
