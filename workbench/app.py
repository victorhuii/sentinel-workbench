"""Local report workbench over Sentinel's existing rules-only pipeline."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
import threading
from urllib.parse import urlsplit
from uuid import uuid4

from sentinel.baseline import annotate_report, finding_identity, load_baseline
from sentinel.config import load_configuration
from sentinel.report.json_report import render_json, report_model_input
from sentinel.report.model import ScanContext, ScanReport, ScanTarget
from sentinel.report.sarif import render_sarif
from sentinel.report.validate_json import validate_report_data
from sentinel.report.validate_sarif import validate_sarif_data
from sentinel.orchestrator import run_scan

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 10 * 1024 * 1024


def parse_report(text):
    if not isinstance(text, str) or len(text.encode()) > MAX_BYTES:
        raise ValueError('Report must be UTF-8 JSON smaller than 10 MiB')
    data = json.loads(text)
    validate_report_data(data)
    return ScanReport.model_validate_json(report_model_input(data))


def markdown(report):
    def safe(value):
        return str(value).replace('`', "'").replace('\n', ' ').replace('\r', ' ').replace('<', '&lt;').replace('>', '&gt;').replace('|', '\\|')
    lines = ['# Sentinel scan review', '', f'Target: {safe(report.target.display_name)}',
             f'Analysis complete: {report.analysis_complete}. Execution successful: {report.execution_successful}.',
             '', 'Completion applies to the selected tier; it is not proof of security.', '']
    if report.baseline:
        b = report.baseline
        lines += [f'Baseline: {b.new_finding_count} new, {b.matched_finding_count} matched, {b.resolved_finding_count} no longer observed.', '']
    for f in report.findings:
        location = f.location.path
        if f.location.kind == 'file':
            location += f':{f.location.range.start_line}'
        lines += [f'## {safe(f.rule_id)} / {safe(f.severity.value)} / {safe(f.title)}', '',
                  f'Location: {safe(location)}. Scanner status: {safe(f.status.value)}.', '',
                  safe(f.description), '', 'Remediation: ' + safe(f.remediation), '']
    lines += ['## Scan warnings', '']
    lines += ['- ' + safe(w.message) for w in report.warnings] or ['None recorded.']
    return '\n'.join(lines) + '\n'


class Workbench:
    def __init__(self, directory, target=None, report=None):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.target = Path(target).resolve() if target else None
        self.lock = threading.RLock()
        self.report = report
        self.job = dict(running=False, error=None)
        self.worker = None
        self.baseline_path = self.directory / 'baseline.json'
        self.notes_path = self.directory / 'notes.db'
        with sqlite3.connect(self.notes_path) as db:
            db.execute('CREATE TABLE IF NOT EXISTS notes(identity TEXT PRIMARY KEY, state TEXT, note TEXT)')
        cached = self.directory / 'latest.json'
        if self.report is None and cached.exists():
            self.report = parse_report(cached.read_text())

    def start_scan(self):
        if self.target is None:
            raise ValueError('Start with --target to enable scanning; imported reports can still be reviewed')
        with self.lock:
            if self.job['running']:
                return {'message': 'Scan already running'}
            self.job = dict(running=True, error=None)
            self.worker = threading.Thread(target=self._scan, daemon=True)
            self.worker.start()
        return {'message': 'Rules-only scan started; prior results remain visible'}

    def _scan(self):
        try:
            configuration = load_configuration(self.target, cli_overrides={'rules_only': True, 'format': 'json'})
            context = ScanContext(scan_id=uuid4(), started_at=datetime.now(timezone.utc), target=ScanTarget(display_name=self.target.name))
            baseline = load_baseline(self.baseline_path) if self.baseline_path.exists() else None
            outcome = run_scan(configuration, context, completed_at=datetime.now(timezone.utc), allow_degraded=False, api_key=None, baseline=baseline)
            self.accept(outcome.report)
        except Exception as exc:
            with self.lock:
                self.job['error'] = str(exc)[:1000]
        finally:
            with self.lock:
                self.job['running'] = False

    def accept(self, report):
        # Keep incomplete reports visible; they can never become a baseline.
        text = render_json(report)
        parse_report(text)
        with self.lock:
            temporary = self.directory / 'latest.pending'
            temporary.write_text(text)
            temporary.replace(self.directory / 'latest.json')
            self.report = report

    def snapshot(self):
        with self.lock:
            data = json.loads(render_json(self.report)) if self.report else None
            notes = {}
            with sqlite3.connect(self.notes_path) as db:
                for identity, state, note in db.execute('SELECT identity,state,note FROM notes'):
                    notes[identity] = {'state': state, 'note': note}
            identities = {str(f.finding_id): finding_identity(f) for f in self.report.findings} if self.report else {}
            return dict(report=data, identities=identities, notes=notes, job=dict(self.job),
                        can_scan=self.target is not None, has_baseline=self.baseline_path.exists())

    def action(self, path, body):
        if path == '/api/scan':
            return self.start_scan()
        with self.lock:
            if self.job['running']:
                raise ValueError('Wait for the current scan before changing the report or baseline')
            if path == '/api/import':
                report = parse_report(body.get('content'))
                if self.baseline_path.exists():
                    report = annotate_report(report, load_baseline(self.baseline_path))
                self.accept(report)
                return {'message': 'Validated report imported locally'}
            if path == '/api/baseline':
                if self.report is None:
                    raise ValueError('Load a report first')
                candidate = self.directory / 'baseline.pending'
                candidate.write_text(render_json(self.report))
                try:
                    load_baseline(candidate)
                    candidate.replace(self.baseline_path)
                finally:
                    candidate.unlink(missing_ok=True)
                self.accept(annotate_report(self.report, load_baseline(self.baseline_path)))
                return {'message': 'Complete report saved as baseline; scanner findings remain visible'}
            if path == '/api/clear-baseline':
                self.baseline_path.unlink(missing_ok=True)
                if self.report:
                    clean = self.report.model_copy(update={'baseline': None, 'findings': tuple(f.model_copy(update={'baseline_matched': None}) for f in self.report.findings)})
                    self.accept(clean)
                return {'message': 'Baseline removed'}
            if path == '/api/note':
                identity = body.get('identity')
                state, note = body.get('state'), body.get('note')
                known = {finding_identity(f) for f in self.report.findings} if self.report else set()
                if identity not in known or state not in ('todo', 'reviewed') or not isinstance(note, str) or len(note) > 2000:
                    raise ValueError('Select a current finding; note limit is 2000 characters')
                with sqlite3.connect(self.notes_path) as db:
                    db.execute('INSERT OR REPLACE INTO notes VALUES(?,?,?)', (identity, state, note))
                return {'message': 'Local review note saved; scanner verdict unchanged'}
        raise ValueError('Unknown action')


def handler_for(app):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def local(self):
            return self.headers.get('Host') in (f'localhost:{self.server.server_port}', f'127.0.0.1:{self.server.server_port}')

        def send(self, code, value, kind='application/json', filename=None):
            data = json.dumps(value).encode() if kind == 'application/json' else value.encode() if isinstance(value, str) else value
            self.send_response(code)
            self.send_header('Content-Type', kind + ('; charset=utf-8' if kind != 'application/octet-stream' else ''))
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self'; base-uri 'none'; frame-ancestors 'none'")
            if filename:
                self.send_header('Content-Disposition', f'attachment; filename="{filename}"')
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if not self.local():
                return self.send(403, {'error': 'Loopback host required'})
            path = urlsplit(self.path).path
            if path == '/api/state':
                return self.send(200, app.snapshot())
            if path in ('/api/export.json', '/api/export.sarif', '/api/export.md'):
                with app.lock:
                    r = app.report
                    if not r:
                        return self.send(404, {'error': 'No report available'})
                    if path.endswith('.json'):
                        return self.send(200, render_json(r), 'application/json; charset=utf-8', 'sentinel-report.json')
                    if path.endswith('.sarif'):
                        text = render_sarif(r)
                        validate_sarif_data(json.loads(text))
                        return self.send(200, text, 'application/json; charset=utf-8', 'sentinel-report.sarif')
                    return self.send(200, markdown(r), 'text/markdown', 'sentinel-review.md')
            assets = {'/': ('index.html', 'text/html'), '/app.js': ('app.js', 'text/javascript'), '/style.css': ('style.css', 'text/css')}
            if path in assets:
                name, kind = assets[path]
                return self.send(200, (ROOT / 'workbench/web' / name).read_bytes(), kind)
            return self.send(404, {'error': 'Not found'})

        def do_POST(self):
            if not self.local():
                return self.send(403, {'error': 'Loopback host required'})
            origin = self.headers.get('Origin')
            if origin and origin not in (f'http://127.0.0.1:{self.server.server_port}', f'http://localhost:{self.server.server_port}'):
                return self.send(403, {'error': 'Same-origin writes required'})
            if self.headers.get('Content-Type', '').split(';')[0] != 'application/json':
                return self.send(415, {'error': 'JSON required'})
            try:
                size = int(self.headers.get('Content-Length', 0))
                if not 0 < size <= MAX_BYTES + 10000:
                    raise ValueError('Request is empty or too large')
                body = json.loads(self.rfile.read(size))
                if not isinstance(body, dict):
                    raise ValueError('JSON object required')
                return self.send(200, app.action(urlsplit(self.path).path, body))
            except Exception as exc:
                return self.send(400, {'error': str(exc)[:1000]})
    return Handler


def main():
    parser = argparse.ArgumentParser(description='Sentinel local rules-only report workbench')
    parser.add_argument('--target', type=Path)
    parser.add_argument('--report', type=Path)
    parser.add_argument('--demo', action='store_true')
    parser.add_argument('--data', type=Path, default=Path('runtime/workbench'))
    parser.add_argument('--port', type=int, default=8771)
    args = parser.parse_args()
    if args.demo and args.target:
        parser.error('Choose --demo or --target')
    target = ROOT / 'tests/fixtures/vulnerable_server' if args.demo else args.target
    report = parse_report(args.report.read_text()) if args.report else None
    app = Workbench(args.data, target, report)
    server = ThreadingHTTPServer(('127.0.0.1', args.port), handler_for(app))
    if target:
        app.start_scan()
    print(f'Sentinel Workbench: http://127.0.0.1:{server.server_port}', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
