#!/usr/bin/env python3
"""Generate the CLI command metadata from the NetDoc OpenAPI spec.

Commands and options come from the spec. Each command is bound to the typed
method of the installed netdoc-sdk serving the same HTTP verb and path.

Usage:
    python update_data.py [--spec PATH] [--check]

The output files are generated artifacts - do not edit them manually.
"""

from __future__ import annotations

import argparse
import ast
import importlib.util
import pprint
import re
import subprocess  # nosec B404: only runs ruff, see render_operations
import sys
from pathlib import Path
from typing import Any

import click
import yaml

from netdoc_cli.commands import build_command

REPO_ROOT = Path(__file__).resolve().parent
DEFAULT_SPEC = REPO_ROOT.parent / 'netdoc/docs/api/openapi.yaml'
OPERATIONS_OUTPUT = REPO_ROOT / 'src/netdoc_cli/_generated_operations.py'
REFERENCE_OUTPUT = REPO_ROOT / 'docs/commands.md'

API_PREFIX = '/api/v1/'
HTTP_METHODS = ('get', 'post', 'put', 'patch', 'delete')

# Endpoints used by collectors, or replaced by a hand written command (login)
EXCLUDED_OPERATIONS = {
    'collectors_heartbeat_create',
    'discovery_jobs_claim_create',
    'discovery_jobs_complete_create',
    'discovery_jobs_push_discovered_device_create',
    'tokens_create',
}

VERBS = {'partial_update': 'update', 'retrieve': 'get', 'destroy': 'delete'}

# Body fields never accepted as plain command line values (shell history)
SECRET_FIELDS = {'password', 'secret'}


class Spec:
    """The parts of the OpenAPI document needed to build the options."""

    def __init__(self, data: dict[str, Any]) -> None:
        """Keep the named schemas, to resolve the references."""
        self.schemas: dict[str, Any] = data.get('components', {}).get('schemas', {})

    def resolve(self, schema: dict[str, Any]) -> dict[str, Any]:
        """Follow $ref and merge the allOf/oneOf wrappers emitted by drf-spectacular."""
        if '$ref' in schema:
            return self.resolve(self.schemas[schema['$ref'].split('/')[-1]])
        for key in ('allOf', 'oneOf', 'anyOf'):
            if key not in schema:
                continue
            merged: dict[str, Any] = {k: v for k, v in schema.items() if k != key}
            enum: list[Any] = []
            for part in (self.resolve(item) for item in schema[key]):
                enum += part.get('enum', [])
                merged.setdefault('type', part.get('type'))
            if enum:
                merged['enum'] = enum
            return merged
        return schema

    def describe(self, name: str, schema: dict[str, Any], *, required: bool) -> dict[str, Any]:
        """Return the metadata needed to build one command line option."""
        resolved = self.resolve(schema)
        field: dict[str, Any] = {'name': name, 'type': resolved.get('type') or 'json'}
        if field['type'] == 'array':
            item = self.resolve(resolved.get('items', {}))
            field['type'] = item.get('type') or 'json'
            field['multiple'] = True
            resolved = {**resolved, 'enum': item.get('enum')}
        if field['type'] == 'object':
            field['type'] = 'json'
        if enum := [value for value in resolved.get('enum') or [] if value not in ('', None)]:
            field['enum'] = enum
        if required:
            field['required'] = True
        if resolved.get('nullable'):
            field['nullable'] = True
        if name in SECRET_FIELDS:
            field['hidden_input'] = True
        return field

    def is_paginated(self, operation: dict[str, Any]) -> bool:
        """Tell whether the operation returns pages of results."""
        content = operation['responses'].get('200', {}).get('content', {})
        schema = content.get('application/json', {}).get('schema')
        if not schema:
            return False
        properties = self.resolve(schema).get('properties', {})
        return {'count', 'next', 'results'} <= set(properties)


def sdk_methods() -> dict[tuple[str, str], dict[str, Any]]:
    """Index the SDK endpoint methods by (HTTP verb, relative path).

    The source of the generated module is parsed, so the SDK naming rules do not
    have to be duplicated here.
    """
    module = importlib.util.find_spec('netdoc_sdk._generated_endpoints')
    tree = ast.parse(Path(module.origin).read_text(encoding='utf-8'))
    methods = {}
    for function in (node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)):
        for call in (node for node in ast.walk(function) if isinstance(node, ast.Call)):
            if getattr(call.func, 'attr', None) != '_request':
                continue
            verb, path = call.args[0], call.args[1]
            if isinstance(path, ast.Constant):
                template = path.value
            else:  # f-string with path parameters
                template = ''.join(
                    part.value if isinstance(part, ast.Constant) else f'{{{part.value.id}}}'
                    for part in path.values
                )
            methods[verb.value, template] = {
                'name': function.name,
                'returns_data': any(kw.arg == 'response_model' for kw in call.keywords),
                'accepts_query': function.args.kwarg is not None
                and function.args.kwarg.arg == 'params',
            }
    return methods


def bind_sdk_method(
    operation: dict[str, Any], responses: dict, methods: dict[tuple[str, str], dict]
) -> str:
    """Return the SDK method for an operation, failing if the SDK cannot serve it."""
    label = f'{operation["method"]} {operation["path"]}'
    method = methods.get((operation['method'], operation['path']))
    if method is None:
        raise ValueError(f'{label}: no method in netdoc-sdk, update the SDK')
    has_json = any(
        'application/json' in response.get('content', {})
        for status, response in responses.items()
        if status.startswith('2')
    )
    if has_json and not method['returns_data']:
        raise ValueError(f'{label}: {method["name"]} has no response model')
    if operation['query_params'] and not method['accepts_query']:
        raise ValueError(f'{label}: {method["name"]} does not accept query parameters')
    return method['name']


def command_name(operation_id: str, resource: str, path: str) -> str:
    """Turn an operationId into the command name inside its resource group.

    Examples:
        devices_retrieve       -> get
        devices_interfaces_list -> interfaces-list
        snapshots_pin_create   -> pin
        routes_lookup_retrieve -> lookup
    """
    name = operation_id.removeprefix(resource.replace('-', '_') + '_')
    for suffix, verb in VERBS.items():
        if name == suffix or name.endswith(f'_{suffix}'):
            name = name.removesuffix(suffix) + verb
    # Actions (path not ending with an ID) do not need a trailing CRUD verb
    is_action = not path.endswith('}/') and path != f'{API_PREFIX}{resource}/'
    if is_action:
        name = re.sub(r'_(get|create)$', '', name)
    return name.replace('_', '-')


def build_operation(
    spec: Spec, method: str, path: str, operation: dict, methods: dict
) -> dict[str, Any]:
    """Return the metadata of one command."""
    resource = path.removeprefix(API_PREFIX).split('/')[0]
    path_params, query_params = [], []
    for param in operation.get('parameters', []):
        if param['in'] == 'header':
            # X-Tenant-ID is a global option; any other required header is unsupported
            if param.get('required') and param['name'] != 'X-Tenant-ID':
                raise ValueError(f'{operation["operationId"]}: required header {param["name"]}')
            continue
        field = spec.describe(param['name'], param['schema'], required=param.get('required', False))
        (path_params if param['in'] == 'path' else query_params).append(field)

    # Keep path arguments in URL order
    order = re.findall(r'\{(\w+)\}', path)
    path_params.sort(key=lambda field: order.index(field['name']))

    body_fields = []
    content = operation.get('requestBody', {}).get('content', {})
    if content:
        schema = spec.resolve(content['application/json']['schema'])
        required = set(schema.get('required', []))
        body_fields = [
            spec.describe(name, prop, required=name in required)
            for name, prop in schema.get('properties', {}).items()
            if not prop.get('readOnly')
        ]

    result = {
        'resource': resource,
        'command': command_name(operation['operationId'], resource, path),
        'method': method.upper(),
        'path': path.removeprefix(API_PREFIX),
        'summary': operation.get('summary') or operation['operationId'],
        'paginated': spec.is_paginated(operation),
        'path_params': path_params,
        'query_params': query_params,
        'body_fields': body_fields,
    }
    result['sdk_method'] = bind_sdk_method(result, operation['responses'], methods)
    return result


def build_operations(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Return the metadata of all commands, sorted by resource and name."""
    spec = Spec(data)
    methods = sdk_methods()
    operations = [
        build_operation(spec, method, path, operation, methods)
        for path, item in data['paths'].items()
        for method, operation in item.items()
        if method in HTTP_METHODS and operation['operationId'] not in EXCLUDED_OPERATIONS
    ]
    operations.sort(key=lambda op: (op['resource'], op['command']))

    seen: set[tuple[str, str]] = set()
    for op in operations:
        key = (op['resource'], op['command'])
        if key in seen:
            raise ValueError(f'Duplicated command: {" ".join(key)}')
        seen.add(key)
    return operations


def render_operations(operations: list[dict[str, Any]]) -> str:
    """Return the source of the generated Python module."""
    source = (
        '# GENERATED FILE - do not edit manually.\n'
        '# Run: python update_data.py\n\n'
        '"""Metadata of the CLI commands, one entry per API operation."""\n\n'
        f'OPERATIONS = {pprint.pformat(operations, width=96, sort_dicts=False)}\n'
    )
    # Format as the committed file, or --check would always report it as outdated
    command = [sys.executable, '-m', 'ruff', 'format', '--stdin-filename', str(OPERATIONS_OUTPUT)]
    # Fixed arguments and no shell
    result = subprocess.run(  # nosec B603
        [*command, '-'], input=source, capture_output=True, text=True, check=True
    )
    return result.stdout


# Options added by the CLI to many commands, described once at the top of the page
_COMMON_OPTIONS = {
    '-o, --output [table|json]': 'output format (all commands)',
    '--columns a,b,c': 'fields to show in table output (all commands)',
    '--all': 'fetch every page, starting from the first (paginated lists)',
    '--data JSON': 'request body as JSON, `@file` or `@-` for stdin (commands with a body)',
    '-y, --yes': 'do not ask for confirmation (delete commands)',
}
_COMMON_NAMES = {'output', 'columns', 'all_pages', 'data', 'yes'}


def describe_options(operation: dict[str, Any]) -> str:
    """List the options specific to a command, read from the Click command itself."""
    options = []
    for param in build_command(operation).params:
        if not isinstance(param, click.Option) or param.name in _COMMON_NAMES:
            continue
        text = f'`{" / ".join([*param.opts, *param.secondary_opts])}`'
        options.append(f'{text} (required)' if param.required else text)
    extras = []
    if operation['paginated']:
        extras.append('`--all`')
    if operation['body_fields']:
        extras.append('`--data`')
    if operation['method'] == 'DELETE':
        extras.append('`--yes`')
    return ', '.join(options + extras)


def render_reference(operations: list[dict[str, Any]]) -> str:
    """Return the Markdown page listing all commands."""
    lines = [
        '<!-- GENERATED FILE - run: python update_data.py -->',
        '',
        '# Commands',
        '',
        'One command for each API operation. Arguments in `<>` are mandatory. Fields',
        'marked "(required)" in the API can also be given through `--data`. See `--help`',
        'for the accepted values. Common options:',
        '',
        *(f'- `{option}`: {text}' for option, text in _COMMON_OPTIONS.items()),
    ]
    resource = None
    for op in operations:
        if op['resource'] != resource:
            resource = op['resource']
            lines += ['', f'## {resource}', '']
        args = ''.join(f' <{field["name"]}>' for field in op['path_params'])
        lines.append(f'- `netdoc {resource} {op["command"]}{args}` - {op["summary"]}')
        if options := describe_options(op):
            lines.append(f'  - Options: {options}')
        required = [field['name'] for field in op['body_fields'] if field.get('required')]
        if required:
            names = ', '.join(f'`{name}`' for name in required)
            lines.append(f'  - Required fields: {names}')
    return '\n'.join(lines) + '\n'


def main() -> int:
    """Write the generated files, or check that they are up to date."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--spec', type=Path, default=DEFAULT_SPEC, help='openapi.yaml path')
    parser.add_argument('--check', action='store_true', help='fail if files are outdated')
    args = parser.parse_args()

    operations = build_operations(yaml.safe_load(args.spec.read_text(encoding='utf-8')))
    outputs = {
        OPERATIONS_OUTPUT: render_operations(operations),
        REFERENCE_OUTPUT: render_reference(operations),
    }

    outdated = [
        path
        for path, text in outputs.items()
        if not path.exists() or path.read_text(encoding='utf-8') != text
    ]
    if args.check:
        for path in outdated:
            print(f'Outdated: {path.relative_to(REPO_ROOT)}', file=sys.stderr)
        return 1 if outdated else 0

    for path in outdated:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(outputs[path], encoding='utf-8')
        print(f'Written: {path.relative_to(REPO_ROOT)}')
    print(f'{len(operations)} commands, {len(outdated)} file(s) updated')
    return 0


if __name__ == '__main__':
    sys.exit(main())
