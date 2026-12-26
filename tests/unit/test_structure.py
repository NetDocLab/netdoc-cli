"""The command tree can be built from the generated metadata."""

from click.testing import CliRunner


def test_hand_written_commands():
    from netdoc_cli.main import cli

    assert {'login', 'logout', 'import'} <= set(cli.commands)


def test_every_operation_is_a_command():
    from netdoc_cli._generated_operations import OPERATIONS
    from netdoc_cli.main import cli

    for operation in OPERATIONS:
        assert operation['command'] in cli.commands[operation['resource']].commands


def test_help():
    from netdoc_cli.main import cli

    result = CliRunner().invoke(cli, ['--help'])
    assert result.exit_code == 0, result.output
