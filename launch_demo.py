#!/usr/bin/env python3
"""Loopback-only Explorer launcher; serves one reviewed HTML asset and a bounded local archive verifier."""
import argparse
import gzip
import json
import platform
import shutil
import subprocess
import tempfile
import tarfile
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from heterotrain_explore import verify

ROOT = Path(__file__).resolve().parent
MAX_COMPRESSED = 16 * 2**20
MAX_EXPANDED = 128 * 2**20


def bounded_verify(data):
    """Bound decompression; no member extraction, no persistent private file."""
    if not 0 < len(data) <= MAX_COMPRESSED:
        raise ValueError('Archive must be 1 byte to 16 MiB')
    with tempfile.TemporaryDirectory(prefix='heterotrain-verify-') as tmp:
        packed = Path(tmp) / 'archive.gz'
        packed.write_bytes(data)
        raw = Path(tmp) / 'archive.tar'
        total = 0
        with gzip.open(packed, 'rb') as inp, raw.open('wb') as out:
            while True:
                block = inp.read(2**20)
                if not block:
                    break
                total += len(block)
                if total > MAX_EXPANDED:
                    raise ValueError('Expanded archive exceeds 128 MiB')
                out.write(block)
        with tarfile.open(raw, "r:") as tar:
            for count, _member in enumerate(tar, 1):
                if count > 10000:
                    raise ValueError("Archive member count exceeds 10000")
        result = verify(raw)
        # Do not return arbitrary archive-controlled strings to the browser.
        import hashlib
        return {'status': 'PASS', 'scope': result['scope'],
                'files_verified': result['files_verified'],
                'archive_sha256': hashlib.sha256(data).hexdigest(),
                'missing_expected_count': len(result.get('missing_expected_files') or []),
                'recorded_classification': result.get('recorded_classification')}


class LocalServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, addr, page):
        self.page = page
        self.verify_slot = threading.BoundedSemaphore(1)
        super().__init__(addr, Handler)


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(20)

    def log_message(self, *_args):
        # Private archive contents, names and request paths are never logged.
        pass

    def allowed_host(self):
        return self.headers.get('Host') in {
            f'127.0.0.1:{self.server.server_port}',
            f'localhost:{self.server.server_port}',
        }

    def send_bytes(self, code, payload, mime):
        self.send_response(code)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(payload)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Frame-Options', 'DENY')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; img-src data:; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(payload)

    def reply(self, code, obj):
        self.send_bytes(code, json.dumps(obj, ensure_ascii=False).encode(), 'application/json; charset=utf-8')

    def do_GET(self):
        if not self.allowed_host():
            return self.reply(403, {'error': 'Loopback host required'})
        if self.path in ('/', '/index.html', '/demo/index.html'):
            return self.send_bytes(200, self.server.page, 'text/html; charset=utf-8')
        if self.path == '/api/health':
            return self.reply(200, {'status': 'ok', 'version': '0.2.0', 'scope': 'local-only'})
        return self.reply(404, {'error': 'Not found'})

    do_HEAD = do_GET

    def do_POST(self):
        # No CORS; strict same-origin POST, preventing cross-site form submission.
        if not self.allowed_host() or self.headers.get('Origin') != 'http://' + self.headers.get('Host', ''):
            return self.reply(403, {'error': 'Same-origin loopback request required'})
        if self.path != '/api/verify':
            return self.reply(404, {'error': 'Not found'})
        if self.headers.get('Content-Type') != 'application/octet-stream' or self.headers.get('Transfer-Encoding'):
            return self.reply(415, {'error': 'Expected a raw gzip archive'})
        try:
            size = int(self.headers.get('Content-Length', '0'))
        except ValueError:
            size = 0
        if not 0 < size <= MAX_COMPRESSED:
            return self.reply(413, {'error': 'Archive must be 1 byte to 16 MiB'})
        if not self.server.verify_slot.acquire(blocking=False):
            return self.reply(429, {'error': 'Another verification is running'})
        try:
            data = self.rfile.read(size)
            if len(data) != size:
                raise ValueError('Incomplete request')
            result = bounded_verify(data)
        except Exception as exc:
            # Only return a generic error class, not potentially private archive paths.
            return self.reply(400, {'status': 'FAIL', 'error': type(exc).__name__, 'message': 'Archive invalid, exceeds safety limit, or does not match inventory. Use CLI for details.'})
        finally:
            self.server.verify_slot.release()
        return self.reply(200, result)


def open_browser(url):
    try:
        if 'microsoft' in platform.release().lower():
            for cmd in ('wslview', 'explorer.exe'):
                if shutil.which(cmd):
                    subprocess.Popen([cmd, url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    return
        if not webbrowser.open(url, new=2):
            print('浏览器未自动打开，请点击上方地址。', flush=True)
    except Exception:
        print('浏览器未自动打开，请点击上方地址。', flush=True)


def make_server(port=None):
    page = (ROOT / 'demo/index.html').read_bytes()
    ports = [port] if port is not None else range(8765, 8785)
    for p in ports:
        try:
            return LocalServer(('127.0.0.1', p), page)
        except OSError:
            if port is not None:
                raise
    raise OSError('No free port in 8765–8784; use --port')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--port', type=int, help='Port (default: first free 8765–8784; 0 = OS assigned)')
    p.add_argument('--no-browser', action='store_true')
    a = p.parse_args()
    if a.port is not None and not 0 <= a.port <= 65535:
        p.error('port must be 0–65535')
    try:
        server = make_server(a.port)
    except (OSError, ValueError) as e:
        p.exit(1, f'启动失败: {e}\n')
    url = f'http://127.0.0.1:{server.server_port}/'
    print('\nHeteroTrain Explorer  ·  v0.2.0\n' + '─' * 46)
    print('[PASS] Demo loaded · [PASS] Local server bound')
    print('状态 RUNNING | CPU only | local archive verification')
    print(f'\n点击访问: {url}\n备用地址: http://localhost:{server.server_port}/')
    print('仅本机访问；不会启动训练或向外网发送文件。Ctrl+C 退出。', flush=True)
    if not a.no_browser:
        threading.Thread(target=open_browser, args=(url,), daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\n[STOP] Explorer closed')
    finally:
        server.server_close()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
