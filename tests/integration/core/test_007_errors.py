"""Exit codes and error reporting, as relied upon by scripts."""

import pytest

from netdoc_cli import config


@pytest.mark.parametrize('content', ['{broken', '[]', '{"url": 1, "token": []}'])
def test_damaged_saved_login_is_ignored(admin, content):
    config.config_dir().mkdir(parents=True, exist_ok=True)
    (config.config_dir() / 'config.json').write_text(content, encoding='utf-8')
    assert admin.run('users', 'current')['username'] == 'conftest-admin'
