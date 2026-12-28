"""Unit tests check the structure of the CLI only: no netdoc-sdk, no backend.

netdoc-sdk is replaced by a fake module, so the tests behave the same whether it
is installed or not. Import netdoc_cli inside the tests, never at module level.
"""

import os
import sys
from unittest import mock

import pytest

_REIMPORTED = ('netdoc_cli', 'update_data')


@pytest.fixture(autouse=True)
def _without_sdk():
    """Replace netdoc-sdk with a fake and import the CLI again."""
    fakes = {name: mock.MagicMock() for name in ('netdoc_sdk', 'netdoc_sdk.client')}
    # patch.dict restores sys.modules, so other tests get the real modules back
    with mock.patch.dict(sys.modules, fakes):
        for name in [n for n in sys.modules if n.split('.')[0] in _REIMPORTED]:
            del sys.modules[name]
        yield


@pytest.fixture(autouse=True)
def _isolated_environment(tmp_path, monkeypatch):
    """Never read or write the configuration of whoever runs the tests."""
    monkeypatch.setenv('XDG_CONFIG_HOME', str(tmp_path))
    monkeypatch.chdir(tmp_path)
    for name in [name for name in os.environ if name.startswith('NETDOC_')]:
        monkeypatch.delenv(name)
