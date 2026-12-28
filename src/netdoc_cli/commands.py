"""Build the Click command tree from the generated operation metadata."""

from __future__ import annotations

import json
from typing import Any
from urllib.parse import quote

import click

from netdoc_cli._generated_operations import OPERATIONS
from netdoc_cli.columns import COLUMNS
from netdoc_cli.output import render, use_color
from netdoc_cli.state import State

_TYPES: dict[str, click.ParamType] = {'integer': click.INT, 'number': click.FLOAT}


def _option(field: dict[str, Any], dest: str, *, required: bool, nullable: bool) -> click.Option:
    """Build the Click option of a query parameter or body field."""
    flag = '--' + '-'.join(part for part in field['name'].lower().split('_') if part)
    if field.get('hidden_input'):
        return click.Option(
            [f'--ask-{flag[2:]}', dest], is_flag=True, help=f'Prompt for {field["name"]}'
        )
    if field['type'] == 'boolean':
        return click.Option([f'{flag}/--no-{flag[2:]}', dest], default=None)
    kind: click.ParamType | None = None
    if field.get('enum'):
        choices = [str(v) for v in field['enum']]
        kind = click.Choice([*choices, 'null'] if nullable else choices)
    # Nullable fields are parsed later, so that the literal "null" is accepted
    if kind is None and not field.get('nullable'):
        kind = _TYPES.get(field['type'])
    return click.Option(
        [flag, dest],
        type=kind or click.STRING,
        multiple=field.get('multiple', False),
        required=required,
        help='JSON value' if field['type'] == 'json' else None,
    )


def _convert(field: dict[str, Any], value: Any) -> Any:
    """Convert a command line string into the JSON value expected by the API."""
    if field.get('multiple'):
        return [_convert({**field, 'multiple': False}, item) for item in value]
    if field.get('nullable') and value == 'null':
        return None
    try:
        if field['type'] == 'json':
            return json.loads(value)
        if field['type'] == 'integer':
            return int(value)
    except ValueError as exc:
        raise click.BadParameter(str(exc), param_hint=field['name']) from exc
    return value


def _read_data(raw: str | None) -> dict[str, Any]:
    """Parse --data: inline JSON, @file, or @- for stdin."""
    if raw is None:
        return {}
    try:
        if raw.startswith('@'):
            with click.open_file(raw[1:], encoding='utf-8') as fh:
                raw = fh.read()
        data = json.loads(raw)
    except (OSError, ValueError) as exc:
        raise click.BadParameter(str(exc), param_hint='--data') from exc
    if not isinstance(data, dict):
        raise click.BadParameter('expected a JSON object', param_hint='--data')
    return data


def _build_body(op: dict[str, Any], values: dict[str, Any]) -> dict[str, Any]:
    """Merge --data with the field options and check the required fields."""
    body = _read_data(values.get('data'))
    for index, field in enumerate(op['body_fields']):
        value = values.get(f'b{index}')
        name = field['name']
        if field.get('hidden_input'):
            missing = field.get('required') and name not in body
            if value or missing:
                body[name] = click.prompt(name, hide_input=True, err=True)
        elif value is not None and value != ():
            body[name] = _convert(field, value)
    if missing_fields := [
        f['name'] for f in op['body_fields'] if f.get('required') and f['name'] not in body
    ]:
        raise click.UsageError(f'Missing required fields: {", ".join(missing_fields)}')
    if not body and op['method'] == 'PATCH':
        raise click.UsageError('Nothing to update')
    return body


def _run(op: dict[str, Any], values: dict[str, Any]) -> None:
    """Call the API operation with the command line values and print the result."""
    state = click.get_current_context().ensure_object(State)
    path = op['path']
    args = []
    for index, field in enumerate(op['path_params']):
        identifier = str(values[f'a{index}'])
        if identifier in ('', '.', '..'):
            raise click.BadParameter('invalid identifier', param_hint=field['name'])
        # The SDK puts identifiers in the URL as they are: encode them here
        args.append(quote(identifier, safe=''))
        path = path.replace(f'{{{field["name"]}}}', args[-1])

    params = {}
    for index, field in enumerate(op['query_params']):
        value = values.get(f'q{index}')
        if value is not None and value != ():
            params[field['name']] = list(value) if field.get('multiple') else value

    kwargs = dict(params)
    if op['body_fields']:
        kwargs['data'] = _build_body(op, values)

    with state.client() as client:
        if op['method'] == 'DELETE' and not values['yes']:
            tenant = state.tenant_name or state.tenant
            target = f'{path} on tenant {tenant}' if tenant else path
            click.confirm(f'Delete {target}?', abort=True, err=True)

        if values.get('all_pages'):
            data = client.get_all(op['sdk_method'], *args, **params)
        else:
            data = client.call(op['sdk_method'], *args, **kwargs)

    if data is None:
        click.echo('OK', err=True)
        return
    columns = values['columns']
    render(
        data,
        values['output'] or state.output,
        columns=columns.split(',') if columns else COLUMNS.get((op['resource'], op['command'])),
        color=use_color(state.no_color),
    )


def build_command(op: dict[str, Any]) -> click.Command:
    """Build the Click command of one API operation."""
    params: list[click.Parameter] = [
        click.Argument([f'a{index}'], metavar=field['name'].upper())
        for index, field in enumerate(op['path_params'])
    ]
    used = {'--output', '--columns', '--all', '--data', '--yes', '--help'}
    for prefix, key in (('q', 'query_params'), ('b', 'body_fields')):
        for index, field in enumerate(op[key]):
            # Body requirements are checked after merging --data
            required = key == 'query_params' and field.get('required', False)
            nullable = key == 'body_fields' and field.get('nullable', False)
            option = _option(field, f'{prefix}{index}', required=required, nullable=nullable)
            if clash := used.intersection(option.opts):
                raise ValueError(f'{op["resource"]} {op["command"]}: option clash {clash}')
            used.update(option.opts)
            params.append(option)

    params.append(click.Option(['-o', '--output'], type=click.Choice(['table', 'json'])))
    params.append(click.Option(['--columns'], help='Comma separated list of fields'))
    if op['paginated']:
        params.append(click.Option(['--all', 'all_pages'], is_flag=True, help='Fetch all pages'))
    if op['body_fields']:
        params.append(click.Option(['--data'], help='JSON object, @file or @- (stdin)'))
    if op['method'] == 'DELETE':
        params.append(click.Option(['-y', '--yes'], is_flag=True, help='Do not ask'))

    return click.Command(
        op['command'],
        params=params,
        help=op['summary'],
        callback=lambda **values: _run(op, values),
    )


def register(root: click.Group) -> None:
    """Add one group per resource, with its commands, to the root group."""
    # The generated literal is too heterogeneous for mypy to infer a useful type
    operations: list[dict[str, Any]] = OPERATIONS
    for op in operations:
        group = root.commands.get(op['resource'])
        if not isinstance(group, click.Group):
            group = click.Group(op['resource'], help=f'Manage {op["resource"]}')
            root.add_command(group)
        group.add_command(build_command(op))
