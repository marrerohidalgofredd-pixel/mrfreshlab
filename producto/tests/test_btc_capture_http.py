import json,tempfile,threading,unittest,sqlite3
from pathlib import Path
from unittest.mock import patch
from urllib.request import urlopen
from urllib.error import URLError
from server_v031 import make_server
from btc_capture import Capture

class CaptureHttpTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.path=self.root/'current_btc/observations.db'
        self.server=make_server(0,self.root/'memory.db',input_dir=self.root/'inputs')
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.base=f'http://127.0.0.1:{self.server.server_port}'
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join();self.tmp.cleanup()
    def get(self,route):
        with urlopen(self.base+route) as r:return json.load(r)
    def seed(self):
        capture=Capture(self.path)
        capture.ingest([[0,'10','12','8','10','2',59999,'20',1,'1','10','0']],60001,60001)
        return capture
    def test_empty_get_does_not_create_or_poll(self):
        with patch('btc_capture.public_get',side_effect=AssertionError('Network forbidden')):
            self.assertEqual(self.get('/api/btc-capture')['status'],'EMPTY')
            self.assertFalse(self.path.exists())
    def test_fresh_to_stale_through_http_and_system_page(self):
        self.seed()
        with patch('btc_capture.time.time',return_value=60.002):
            self.assertEqual(self.get('/api/btc-capture')['status'],'FRESH')
        with patch('btc_capture.time.time',return_value=180):
            state=self.get('/api/btc-capture');self.assertEqual(state['status'],'STALE')
            self.assertEqual(self.get('/api/system')['btc_capture']['status'],'STALE')
            with urlopen(self.base+'/sistema') as r:self.assertIn(b'STALE',r.read())
            self.assertFalse(state['execution_eligible'])
    def test_disconnect_survives_http_without_losing_bars(self):
        capture=self.seed()
        def fail(*args):raise URLError('Disconnected')
        capture.poll(fail,lambda:60002)
        state=self.get('/api/btc-capture');self.assertEqual(state['status'],'BLOCKED');self.assertEqual(state['bars'],1)
    def test_corrupt_db_fails_closed(self):
        self.path.parent.mkdir();self.path.write_bytes(b'not sqlite')
        state=self.get('/api/btc-capture')
        self.assertEqual(state['status'],'BLOCKED');self.assertIsNone(state['bars'])
        self.assertFalse(state['live_orders_enabled'])
