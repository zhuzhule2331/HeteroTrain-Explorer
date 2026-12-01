import gzip
import hashlib
import io
import json
import tarfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest.mock import patch

import launch_demo as launcher

ROOT = Path(__file__).resolve().parents[1]


def fixture(unsafe=False, wrong_hash=False):
    payload = b'example bytes'
    name = '../bad' if unsafe else 'evidence/example.txt'
    inv = json.dumps({'files': {name: {'size': len(payload), 'sha256': '0'*64 if wrong_hash else hashlib.sha256(payload).hexdigest()}},
                      'classification': 'TEST_FIXTURE', 'missing_expected_files': []}).encode()
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode='w:gz') as t:
        for n, b in [(name, payload), ('FINAL_INVENTORY.json', inv)]:
            m = tarfile.TarInfo(n); m.size = len(b); t.addfile(m, io.BytesIO(b))
    return out.getvalue()


class TestBoundedVerifier(unittest.TestCase):
    def test_archive_pass(self):
        data = fixture()
        result = launcher.bounded_verify(data)
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(result['files_verified'], 1)
        self.assertEqual(result['archive_sha256'], hashlib.sha256(data).hexdigest())

    def test_bad_path_and_hash(self):
        for data in (fixture(unsafe=True), fixture(wrong_hash=True), b'not gzip'):
            with self.subTest(data=data[:8]), self.assertRaises((ValueError, OSError)):
                launcher.bounded_verify(data)

    def test_decompression_limit(self):
        with patch.object(launcher, 'MAX_EXPANDED', 16), self.assertRaises(ValueError):
            launcher.bounded_verify(gzip.compress(b'x'*100))

    def test_embedded_metrics_match(self):
        html = (ROOT/'demo/index.html').read_text()
        marker = '<script type="application/json" id="recorded">'
        embedded = html.split(marker,1)[1].split('</script>',1)[0]
        self.assertEqual(json.loads(embedded),json.loads((ROOT/'data/recorded_metrics.json').read_text()))


class TestLocalServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = launcher.make_server(0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f'http://127.0.0.1:{cls.server.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.thread.join(timeout=2)

    def request(self,path, data=None, origin=None, host=None):
        headers={}
        if data is not None: headers['Content-Type']='application/octet-stream'
        if origin: headers['Origin']=origin
        if host: headers['Host']=host
        req=urllib.request.Request(self.url+path,data=data,headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=5) as res:
                return res.status,res.read()
        except urllib.error.HTTPError as e:
            return e.code,e.read()

    def test_health_and_page(self):
        self.assertEqual(self.server.server_address[0],'127.0.0.1')
        code,body=self.request('/api/health');self.assertEqual(code,200);self.assertEqual(json.loads(body)['version'],'0.2.0')
        code,body=self.request('/');self.assertEqual(code,200);self.assertIn(b'HeteroTrain Explorer',body)

    def test_no_directory_exposure(self):
        for path in ('/.git/config','/data/recorded_metrics.json','/../LICENSE','/demo/../LICENSE'):
            self.assertEqual(self.request(path)[0],404)

    def test_same_origin_only(self):
        self.assertEqual(self.request('/api/verify',fixture())[0],403)
        self.assertEqual(self.request('/api/verify',fixture(),'http://example.invalid')[0],403)
        self.assertEqual(self.request('/api/health',host='example.invalid')[0],403)

    def test_verify_api(self):
        code,body=self.request('/api/verify',fixture(),self.url)
        self.assertEqual(code,200);self.assertEqual(json.loads(body)['files_verified'],1)
        self.assertEqual(self.request('/api/verify',fixture(wrong_hash=True),self.url)[0],400)

    def test_port_fallback(self):
        # Explicit occupied port fails, OS allocated port works.
        with self.assertRaises(OSError): launcher.make_server(self.server.server_port)
        s=launcher.make_server(0)
        try: self.assertNotEqual(s.server_port,self.server.server_port)
        finally: s.server_close()


if __name__ == '__main__': unittest.main()
