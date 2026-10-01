import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError
from server_v012 import make_server

class LivingOfficeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.server = make_server(0, Path(self.tmp.name) / 'memory.db')
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f'http://127.0.0.1:{self.server.server_port}'
    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.tmp.cleanup()
    def get(self, path):
        with urlopen(self.url + path) as response:
            return response.read()
    def test_additive_state_preserves_paper_and_ten_agents(self):
        s = json.loads(self.get('/api/state'))
        self.assertEqual(s['version'], '0.11')
        self.assertEqual(s['presentation']['version'], '0.12')
        self.assertEqual(s['mode'], 'PAPER_ONLY')
        self.assertFalse(s['risk_gate']['live_orders_enabled'])
        self.assertFalse(s['trade_intent']['live_order'])
        self.assertEqual(len(s['departments']), 10)
        self.assertIsNone(s['presentation']['pnl'])
        self.assertFalse(s['presentation']['market_connected'])
    def test_refresh_does_not_duplicate_memory_or_decisions(self):
        first = json.loads(self.get('/api/state'))
        second = json.loads(self.get('/api/state'))
        self.assertEqual(first['council'], second['council'])
        self.assertEqual(first['memory_network'], second['memory_network'])
        self.assertFalse(second['recalculated'])
    def test_original_view_and_assets_available(self):
        for path, expected in [('/', b'Living Trading Office'), ('/oficina_v011.html', b'v0.11'), ('/office.js', b'function render'), ('/office.css', b'prefers-reduced-motion')]:
            self.assertIn(expected, self.get(path))
    def test_memory_endpoint_matches_state(self):
        state = json.loads(self.get('/api/state'))
        self.assertEqual(state['memory_network'], json.loads(self.get('/api/memory')))
    def test_unknown_paths_not_served(self):
        for path in ['/demo_reports.json', '/data/demo_memory.db', '/../decision_council.py']:
            with self.assertRaises(HTTPError) as context:
                self.get(path)
            self.assertEqual(context.exception.code, 404)
