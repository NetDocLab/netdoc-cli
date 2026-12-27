"""Formatting of the data as table or JSON."""

import json

PAGE = {'count': 3, 'results': [{'name': 'HQ', 'active': True, 'city': None, 'tags': ['a']}]}


def render(data, fmt='table', **kwargs):
    from netdoc_cli.output import render

    render(data, fmt, **kwargs)


def test_table(capsys):
    render(PAGE)

    out, err = capsys.readouterr()
    header, _, row = out.splitlines()
    assert header.split() == ['name', 'active', 'city']  # Nested values are left out
    assert row.split() == ['HQ', 'yes', '-']
    assert '1 of 3' in err


def test_table_columns(capsys):
    render(PAGE, columns=['tags', 'name'])

    header, _, row = capsys.readouterr().out.splitlines()
    assert header.split() == ['tags', 'name']
    assert row.split() == ['["a"]', 'HQ']


def test_empty_table(capsys):
    render([])

    assert capsys.readouterr().out == 'No results\n'


def test_json(capsys):
    render(PAGE, 'json')

    assert json.loads(capsys.readouterr().out) == PAGE


def test_control_characters_are_not_printed(capsys):
    data = {'name': 'a\x1b[2J\x9b\x7f'}

    render(data)
    render(data, 'json')

    out = capsys.readouterr().out
    assert not {'\x1b', '\x9b', '\x7f'} & set(out)
