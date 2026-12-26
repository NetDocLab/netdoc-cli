import json

import httpx2 as httpx
import pytest
from click.testing import CliRunner

from netdoc_cli.main import cli
from netdoc_cli.state import State

STAMPS = {'created_at': '2026-01-01T00:00:00Z', 'updated_at': '2026-01-01T00:00:00Z'}


@pytest.fixture(autouse=True)
def _isolated_config(tmp_path, monkeypatch):
    monkeypatch.setenv('XDG_CONFIG_HOME', str(tmp_path / 'config'))


class Backend:
    """Minimal fake of the endpoints used by the import."""

    def __init__(self, *, active=True, queued=True, reject=()):
        self.active, self.queued, self.reject = active, queued, reject
        self.calls: list[str] = []
        self.pushed: list[dict] = []
        self.status = None

    def collector(self, id, name, active):
        return {
            'id': id,
            'user': 'u',
            'name': name,
            'version': '1',
            'is_active': active,
            'scan_networks': False,
            'canonical_devices': [],
            'sites': [],
            'domain_ranges': [],
            'network_ranges': [],
            **STAMPS,
        }

    def __call__(self, request):
        path = request.url.path.removeprefix('/api/v1/').strip('/')
        self.calls.append(path)
        body = json.loads(request.content) if request.content else {}
        assert request.headers['Authorization'] == 'Token c'
        assert 'X-Tenant-ID' not in request.headers
        if path == 'collectors/heartbeat':
            return httpx.Response(200, json=self.collector('me', body['name'], self.active))
        if path == 'discovery-jobs/claim':
            if not self.queued:
                return httpx.Response(204)
            job = {'id': 'job', 'run': 'run', 'claim_token': 'claim', 'idempotency_key': 'k'}
            job |= {'network_ranges': [], 'known_ip_addresses': [], 'credentials': []}
            return httpx.Response(200, json=job | {'inventory': {}})
        if path == 'discovery-jobs/job/push-discovered-device':
            if body.get('discovery_address') in self.reject:
                return httpx.Response(400, json={'detail': 'rejected'})
            self.pushed.append(body)
            status = dict.fromkeys(
                [
                    'cancellation_acknowledged_at',
                    'claimed_at',
                    'last_heartbeat_at',
                    'lease_expires_at',
                    'timeout_at',
                ]
            )
            status |= {'status': 'claimed', 'attempt': 1, 'max_attempts': 3, **STAMPS}
            return httpx.Response(200, json=status)
        assert path == 'discovery-jobs/job/complete'
        self.status = body['status']
        return httpx.Response(204)


def write_meta(directory, name, **values):
    directory.mkdir(parents=True, exist_ok=True)
    meta = {
        'name': name,
        'username': 'admin',
        'discovery_address': '192.0.2.1',
        'discovery_mode': 'netmiko:cisco:ios:ssh',
        'canonical_device': None,
        'credential': 'cred',
        'raw_payload': {'show version': 'x'},
        'logs': [{'level': 'INFO', 'message': 'ok', 'unknown': 1}],
        **values,
    }
    (directory / f'{name}-meta.json').write_text(json.dumps(meta))


def run_import(backend, *args):
    state = State(url='https://netdoc.test', token='c', transport=httpx.MockTransport(backend))
    return CliRunner().invoke(cli, ['import', *args], obj=state)


def test_import_latest_snapshot(tmp_path):
    write_meta(tmp_path / '20260101-000000', 'old')
    write_meta(tmp_path / '20260201-000000', 'new')
    write_meta(tmp_path / '20260201-000000', 'known', canonical_device='dev', raw_payload=None)
    backend = Backend()
    result = run_import(backend, str(tmp_path))
    assert result.exit_code == 0, result.output
    assert backend.status == 'completed'
    known, new = backend.pushed
    assert known == {
        'canonical_device': 'dev',
        'raw_payload': None,
        'logs': [{'level': 'INFO', 'message': 'ok'}],
        'idempotency_key': 'k',
    }
    assert new['credential'] == 'cred'
    assert new['discovery_address'] == '192.0.2.1'


def test_invalid_file_creates_nothing(tmp_path):
    write_meta(tmp_path, 'bad', credential=None)
    backend = Backend()
    result = run_import(backend, str(tmp_path))
    assert result.exit_code == 1
    assert '--credential' in result.output
    assert backend.calls == []


def test_rejected_device_still_closes_job(tmp_path):
    write_meta(tmp_path, 'a')
    write_meta(tmp_path, 'b', discovery_address='192.0.2.2')
    backend = Backend(reject=('192.0.2.1',))
    result = run_import(backend, str(tmp_path))
    assert result.exit_code == 1
    assert len(backend.pushed) == 1
    assert backend.status == 'completed'


@pytest.mark.parametrize('kwargs', [{'active': False}, {'queued': False}])
def test_nothing_pushed_without_a_job(tmp_path, kwargs):
    write_meta(tmp_path, 'a')
    backend = Backend(**kwargs)
    result = run_import(backend, str(tmp_path))
    assert result.exit_code == 1
    assert backend.pushed == []
    assert backend.status is None


@pytest.mark.parametrize(('chosen', 'expected'), [(None, 300.0), (7.0, 7.0)])
def test_timeout_can_be_chosen(tmp_path, chosen, expected):
    write_meta(tmp_path, 'a')
    seen = []

    def handler(request):
        seen.append(request.extensions['timeout']['read'])
        return Backend()(request)

    transport = httpx.MockTransport(handler)
    state = State(url='https://netdoc.test', token='c', timeout=chosen, transport=transport)
    CliRunner().invoke(cli, ['import', str(tmp_path)], obj=state)
    assert seen[0] == expected


def test_job_left_open_is_reported(tmp_path):
    write_meta(tmp_path, 'a')
    backend = Backend()

    def handler(request):
        if request.url.path.endswith('/complete/'):
            return httpx.Response(500, json={'detail': 'boom'})
        return backend(request)

    result = run_import(handler, str(tmp_path))
    assert result.exit_code == 1
    assert 'still open' in result.output
