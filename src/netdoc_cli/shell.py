"""Interactive shell built on prompt_toolkit.

Built-ins:
    <group>          enter a context (e.g. "devices")
    ..  / exit       leave the context ("exit" at top level quits)
    use tenant <name|id>  impersonate a tenant (superusers)
    use tenant       stop impersonating
    ?                show the help of the current line
"""

from __future__ import annotations

import re
import shlex
import time
from typing import override

import click
from click.shell_completion import ShellComplete
from prompt_toolkit import PromptSession
from prompt_toolkit.application import run_in_terminal
from prompt_toolkit.completion import Completer, Completion, ThreadedCompleter
from prompt_toolkit.filters import Condition
from prompt_toolkit.history import FileHistory, History, InMemoryHistory
from prompt_toolkit.key_binding import KeyBindings

from netdoc_cli import config
from netdoc_cli.state import State

# Built-ins offered together with the commands, with their description
_BUILTINS = {'use': 'Impersonate a tenant', 'exit': 'Leave the context or the shell'}
_USE_TENANT = re.compile(r'\s*use\s+tenant\s+')
_TENANT_CACHE_SECONDS = 60
# Lines holding a secret are not written to the history file
_SECRET_OPTION = re.compile(r'(^|\s)--(token|api-key|password)($|[\s=])')
# Secrets written inside the JSON of --data
_SECRET_KEY = re.compile(r'["\'](password|secret|token)["\']\s*:', re.IGNORECASE)


class SafeHistory(FileHistory):
    """Keep passwords and API keys out of the history file."""

    @override
    def store_string(self, string: str) -> None:
        """Save the line, unless it holds a secret."""
        # Also check the words as the command receives them, without quotes and escapes
        try:
            words = ' '.join(shlex.split(string))
        except ValueError:  # Unclosed quote
            words = ''
        line = f'{string}\n{words}'
        if not (_SECRET_OPTION.search(line) or _SECRET_KEY.search(line)):
            super().store_string(string)


class NetDocCompleter(Completer):
    """Reuse the Click completion engine used by bash, zsh and fish."""

    def __init__(self, cli: click.Group, context: list[str], state: State) -> None:
        """Complete the commands of the current context."""
        self.engine = ShellComplete(cli, {}, 'netdoc', '_NETDOC_COMPLETE')
        self.context = context
        self.state = state
        self._tenants: list[str] = []
        self._tenants_key: tuple | None = None
        self._tenants_time = 0.0

    def _tenant_names(self) -> list[str]:
        """Return the tenant names, cached for a short time."""
        if not self.state.token:  # Never ask for a password while completing
            return []
        key = (self.state.url, self.state.token)
        expired = time.monotonic() - self._tenants_time > _TENANT_CACHE_SECONDS
        if key != self._tenants_key or expired:
            try:
                self._tenants = self.state.tenant_names()
            except click.ClickException:  # Not a superuser, or server unreachable
                self._tenants = []
            self._tenants_key, self._tenants_time = key, time.monotonic()
        return self._tenants

    def _complete_tenant(self, typed: str):
        """Complete the name after "use tenant"."""
        # Names may contain spaces: match the whole rest of the line
        prefix = typed.lstrip('\'"').lower()
        for name in self._tenant_names():
            if name.lower().startswith(prefix):
                yield Completion(shlex.quote(name), start_position=-len(typed), display=name)

    @override
    def get_completions(self, document, complete_event):
        """Yield the completions of the text before the cursor."""
        text = document.text_before_cursor
        if match := _USE_TENANT.match(text):
            yield from self._complete_tenant(text[match.end() :])
            return
        try:
            args = shlex.split(text)
        except ValueError:  # Unclosed quote while typing
            return
        incomplete = args.pop() if args and not text[-1:].isspace() else ''
        if args == ['use']:
            if 'tenant'.startswith(incomplete):
                yield Completion('tenant', start_position=-len(incomplete))
            return
        if not args:
            for word, meta in _BUILTINS.items():
                if word.startswith(incomplete):
                    yield Completion(word, start_position=-len(incomplete), display_meta=meta)
        for item in self.engine.get_completions(self.context + args, incomplete):
            yield Completion(item.value, start_position=-len(incomplete), display_meta=item.help)


def show_help(cli: click.Group, args: list[str]) -> None:
    """Print the help of the deepest command matched by args."""
    command: click.Command = cli
    ctx = click.Context(cli, info_name='netdoc')
    for arg in args:
        child = command.commands.get(arg) if isinstance(command, click.Group) else None
        if child is None:
            break
        command, ctx = child, click.Context(child, info_name=arg, parent=ctx)
    click.echo(command.get_help(ctx))


def execute(cli: click.Group, state: State, context: list[str], line: str) -> bool:
    """Run one line of input. Return False when the shell must terminate."""
    try:
        args = shlex.split(line)
    except ValueError as exc:
        click.echo(f'Error: {exc}', err=True)
        return True
    if not args:
        return True

    if args[0] in ('exit', 'quit', '..'):
        if context:
            context.pop()
            return True
        return args[0] == '..'
    if args[:2] == ['use', 'tenant'] and len(args) <= 3:
        if len(args) == 2:
            state.clear_tenant()
            return True
        try:
            state.select_tenant(args[2])
        except click.ClickException as exc:
            exc.show()
        except (click.Abort, KeyboardInterrupt, EOFError):
            click.echo('Aborted', err=True)
        return True
    if args[-1] == '?':
        show_help(cli, context + args[:-1])
        return True
    group = cli.commands.get(args[0])
    if not context and len(args) == 1 and isinstance(group, click.Group):
        context.append(args[0])
        return True

    saved_at = config.saved_at()
    try:
        # A copy of the state keeps per-command global options local to this line
        cli.main(
            args=context + args,
            prog_name='netdoc',
            obj=State(**vars(state)),
            standalone_mode=False,
        )
    except click.ClickException as exc:
        exc.show()
    except (click.Abort, KeyboardInterrupt, EOFError):
        click.echo('Aborted', err=True)
    # A successful "login" or "logout" changes the saved credentials
    if config.saved_at() != saved_at:
        saved = config.load()
        state.token = saved.get('token')
        if state.token:  # "login": use its server. "logout" keeps the session one
            state.url = saved.get('url', state.url)
        state.username = state.password = state.api_key = None
        state.clear_tenant()  # The new user may not be a superuser
    return True


def prompt_text(state: State, context: list[str]) -> str:
    """Return the prompt, showing the tenant and the context."""
    tenant = state.tenant_name or state.tenant
    text = f'netdoc[{tenant}]' if tenant else 'netdoc'
    if context:
        text += f'({" ".join(context)})'
    return f'{text}> '


def _open_history() -> History:
    """Return the history file, readable by its owner only."""
    path = config.config_dir() / 'history'
    try:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        path.touch(mode=0o600)
        path.chmod(0o600)  # Also fix a file created by an older version
    except OSError as exc:
        click.echo(f'Warning: history not saved, cannot write {path}: {exc.strerror}', err=True)
        return InMemoryHistory()
    return SafeHistory(str(path))


def run_shell(cli: click.Group, state: State) -> None:
    """Read and run lines until the user quits."""
    context: list[str] = []
    bindings = KeyBindings()

    @Condition
    def at_word_start() -> bool:
        """Tell whether "?" asks for help instead of being typed."""
        text = session.default_buffer.document.text_before_cursor
        return not text or text[-1].isspace()

    @bindings.add('?', filter=at_word_start)
    def _help(event) -> None:
        """Show the help of the line, keeping what was typed."""
        args = event.current_buffer.text.split()
        run_in_terminal(lambda: show_help(cli, context + args))

    session: PromptSession = PromptSession(
        history=_open_history(),
        # Tenant names come from the API: never block typing while loading them
        completer=ThreadedCompleter(NetDocCompleter(cli, context, state)),
        complete_while_typing=True,
        key_bindings=bindings,
    )
    click.echo('NetDoc shell. TAB completes, ? shows help, Ctrl-D quits.')
    try:  # Once per session: every line then reuses the token
        state.authenticate()
    except click.ClickException as exc:
        exc.show()
        state.username = state.password = None
    except click.Abort:
        state.username = state.password = None
    if state.tenant:
        try:
            state.select_tenant(state.tenant)
        except click.ClickException as exc:
            exc.show()
            state.clear_tenant()
    while True:
        try:
            line = session.prompt(prompt_text(state, context))
        except KeyboardInterrupt:
            continue
        except EOFError:
            break
        if not execute(cli, state, context, line):
            break
