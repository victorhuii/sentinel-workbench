"""Workbench regressions over the upstream canonical report contract."""
import json
import http.client
from http.server import ThreadingHTTPServer
import threading
from pathlib import Path
from unittest.mock import patch

import pytest
from tests.conftest import sample_finding, forbid_live_openai_transport  # noqa: F401
from tests.test_baseline import _report
from sentinel.report.json_report import render_json
from sentinel.errors import InfrastructureError
from sentinel.report.validate_sarif import validate_sarif_data
from workbench.app import Workbench, handler_for, markdown, parse_report


def test_strict_report_rejection(sample_finding):
    report = _report((sample_finding,))
    assert parse_report(render_json(report)).summary.total == 1
    for content in ('{}', '[]', 'invalid', 'x' * (11 * 1024 * 1024)):
        with pytest.raises(Exception):
            parse_report(content)
    data = json.loads(render_json(report))
    data['summary']['total'] = 0
    with pytest.raises(Exception):
        parse_report(json.dumps(data))


def test_baseline_and_notes_do_not_change_verdict(tmp_path, sample_finding):
    report = _report((sample_finding,))
    app = Workbench(tmp_path, report=report)
    app.accept(report)
    before = report.findings[0].status
    app.action('/api/baseline', {})
    state = app.snapshot()
    assert state['report']['baseline']['matched_finding_count'] == 1
    identity = next(iter(state['identities'].values()))
    app.action('/api/note', {'identity': identity, 'state': 'reviewed', 'note': '<script>inert note</script>'})
    reopened = Workbench(tmp_path)
    assert reopened.snapshot()['notes'][identity]['state'] == 'reviewed'
    assert reopened.report.findings[0].status == before
    app.action('/api/clear-baseline', {})
    assert app.report.baseline is None
    assert all(f.baseline_matched is None for f in app.report.findings)


def test_incomplete_cannot_replace_baseline(tmp_path, sample_finding):
    app = Workbench(tmp_path, report=_report((sample_finding,)))
    app.action('/api/baseline', {})
    original = app.baseline_path.read_bytes()
    app.accept(_report((sample_finding,), complete=False))
    with pytest.raises(Exception):
        app.action('/api/baseline', {})
    assert app.baseline_path.read_bytes() == original
    assert app.snapshot()['report']['analysisComplete'] is False


def test_invalid_note_and_no_target(tmp_path, sample_finding):
    app = Workbench(tmp_path, report=_report((sample_finding,)))
    with pytest.raises(ValueError):
        app.start_scan()
    with pytest.raises(ValueError):
        app.action('/api/note', {'identity': 'not-a-finding', 'state': 'reviewed', 'note': 'x'})
    with pytest.raises(InfrastructureError):
        app.action('/api/import', {'content': '{}'})
    assert app.report.summary.total == 1


def test_scan_explicitly_selects_offline_tier(tmp_path, sample_finding):
    report = _report((sample_finding,))
    app = Workbench(tmp_path, target=tmp_path)
    class Outcome:
        pass
    outcome = Outcome(); outcome.report = report
    with patch('workbench.app.load_configuration') as config, patch('workbench.app.run_scan', autospec=True, return_value=outcome) as scan:
        app.start_scan(); app.worker.join(timeout=5)
    assert config.call_args.kwargs['cli_overrides']['rules_only'] is True
    assert scan.call_args.kwargs['api_key'] is None
    assert scan.call_args.kwargs['allow_degraded'] is False
    assert app.report.summary.total == 1


def test_real_rules_only_fixture(tmp_path):
    target = Path(__file__).resolve().parents[2] / 'tests/fixtures/vulnerable_server'
    app = Workbench(tmp_path, target=target)
    app.start_scan(); app.worker.join(timeout=60)
    assert not app.job['running']
    assert app.job['error'] is None
    assert app.report.analysis_complete
    assert app.report.execution_successful
    assert app.report.gpt_review is None
    assert app.report.summary.total == 7
    with patch('workbench.app.load_configuration', side_effect=ValueError('fixture failure')):
        app.start_scan(); app.worker.join(timeout=5)
    assert app.job['error'] == 'fixture failure'
    assert app.report.summary.total == 7


def test_markdown_escapes_source_html(sample_finding):
    report = _report((sample_finding.model_copy(update={'title': '<script>bad</script>'}),))
    text = markdown(report)
    assert '<script>' not in text
    assert '&lt;script&gt;' in text
    assert 'not proof of security' in text


def test_http_exports_and_write_boundaries(tmp_path, sample_finding):
    app = Workbench(tmp_path, report=_report((sample_finding,)))
    server = ThreadingHTTPServer(('127.0.0.1', 0), handler_for(app))
    thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
    def request(method, path, body=None, headers=None):
        connection = http.client.HTTPConnection('127.0.0.1', server.server_port)
        connection.request(method, path, json.dumps(body) if body is not None else None, headers or {'Content-Type': 'application/json'})
        response = connection.getresponse(); result = response.status, response.read(); connection.close(); return result
    try:
        for route in ('/', '/app.js', '/style.css', '/api/state', '/api/export.json', '/api/export.md'):
            assert request('GET', route)[0] == 200
        status, text = request('GET', '/api/export.sarif')
        assert status == 200
        validate_sarif_data(json.loads(text))
        assert request('GET', '/../../etc/passwd')[0] == 404
        assert request('GET', '/', headers={'Host': 'evil.example'})[0] == 403
        assert request('POST', '/api/baseline', {}, {'Content-Type': 'application/json', 'Origin': 'https://evil.example'})[0] == 403
        assert request('POST', '/api/baseline', {}, {'Content-Type': 'text/plain'})[0] == 415
        assert request('POST', '/api/baseline', [])[0] == 400
    finally:
        server.shutdown(); server.server_close(); thread.join()
