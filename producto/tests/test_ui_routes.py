import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from server_v031 import make_server
from ui_routes import ASSETS


class UiRouteTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.ui = self.root / 'ui'
        self.patch = patch('ui_routes.UI_ROOT', self.ui)
        self.patch.start()
        self.server = make_server(0, self.root / 'data/memory.db', input_dir=self.root / 'inputs')
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f'http://127.0.0.1:{self.server.server_port}'

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.patch.stop()
        self.tmp.cleanup()

    def seed(self):
        for name in ASSETS:
            target = self.ui / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(('asset:' + name).encode())

    def test_page_and_relative_assets_with_demo_query(self):
        self.seed()
        for route in ('/estado', '/estado/', '/ui_v040/estado.html'):
            with urlopen(self.base + route + '?fuente=demo') as result:
                self.assertEqual(result.read(), b'asset:estado.html')
        for prefix in ('/', '/estado/', '/ui_v040/'):
            for name, mime in ASSETS.items():
                with urlopen(self.base + prefix + name) as result:
                    self.assertEqual(result.read(), ('asset:' + name).encode())
                    self.assertEqual(result.headers.get_content_type(), mime)
                    self.assertEqual(result.headers['Cache-Control'], 'no-store')
                    self.assertEqual(result.headers['X-Content-Type-Options'], 'nosniff')

    def test_missing_delivery_is_explicit_and_system_still_works(self):
        with self.assertRaises(HTTPError) as caught:
            urlopen(self.base + '/estado')
        self.assertEqual(caught.exception.code, 503)
        self.assertIn(b'/sistema', caught.exception.read())
        with urlopen(self.base + '/api/system') as result:
            self.assertFalse(json.load(result)['live_orders_enabled'])
        self.assertFalse(self.ui.exists())

    def test_unlisted_files_and_traversal_not_exposed(self):
        self.seed()
        (self.ui / 'secret.txt').write_text('secret')
        for route in ('/ui_v040/', '/ui_v040/secret.txt', '/ui_v040/../secret.txt',
                      '/estado/%2e%2e/secret.txt', '/fixtures/secret.json'):
            with self.assertRaises(HTTPError) as caught:
                urlopen(self.base + route)
            self.assertEqual(caught.exception.code, 404)

    def test_host_guard_applies_to_ui(self):
        self.seed()
        request = Request(self.base + '/estado', headers={'Host': 'untrusted.example'})
        with self.assertRaises(HTTPError) as caught:
            urlopen(request)
        self.assertEqual(caught.exception.code, 403)
