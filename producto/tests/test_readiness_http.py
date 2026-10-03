import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from server_v031 import make_server
from btc_capture import Capture
from btc_supervisor import instrument, write_json
from test_btc_supervisor import metadata


class ReadinessHttpTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.server=make_server(0,self.root/'memory.db',input_dir=self.root/'inputs')
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.url=f'http://127.0.0.1:{self.server.server_port}/api/paper-readiness'

    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join();self.tmp.cleanup()

    def get(self):
        with urlopen(self.url) as response:
            self.assertEqual(response.headers['Cache-Control'],'no-store')
            return json.load(response)

    def seed(self):
        directory=self.root/'current_btc';directory.mkdir()
        Capture(directory/'observations.db').ingest(
            [[0,'10','12','8','10','2',59999,'20',1,'1','10','0']],60001,60001)
        write_json(directory/'instrument.json',instrument(metadata(),60001))

    def test_missing_data_get_is_read_only(self):
        before={str(p.relative_to(self.root)):p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        with patch('btc_capture.public_get',side_effect=AssertionError('No fetching')):
            result=self.get()
        after={str(p.relative_to(self.root)):p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(before,after)
        self.assertFalse(result['paper_ready']);self.assertIn('CURRENT_DATA',result['blockers'])

    def test_recalculates_freshness_ignoring_saved_report(self):
        self.seed()
        directory=self.root/'diagnostics';directory.mkdir()
        write_json(directory/'paper_readiness.json',{'paper_ready':True,'data_ready':True})
        with patch('paper_readiness.time.time',return_value=60.002):
            fresh=self.get()
        with patch('paper_readiness.time.time',return_value=200):
            stale=self.get()
        self.assertTrue(fresh['data_ready']);self.assertFalse(stale['data_ready'])
        self.assertFalse(fresh['paper_ready']);self.assertFalse(stale['execution_eligible'])
        self.assertGreater(stale['observed_at'],fresh['observed_at'])
        self.assertIn('CURRENT_DATA',stale['blockers'])

    def test_bad_metadata_and_database_return_blockers(self):
        self.seed()
        (self.root/'current_btc/instrument.json').write_text('{broken')
        (self.root/'current_btc/observations.db').write_bytes(b'broken')
        result=self.get()
        self.assertIn('CURRENT_DATA',result['blockers'])
        self.assertIn('INSTRUMENT_METADATA',result['blockers'])
        self.assertFalse(result['live_orders_enabled'])

    def test_host_guard_and_no_unauthorized_mutation(self):
        requests=[(Request(self.url,headers={'Host':'untrusted.example'}),403),
                  (Request(self.url,data=b'{}',headers={'Content-Type':'application/json'}),403)]
        for request,code in requests:
            with self.assertRaises(HTTPError) as caught:urlopen(request)
            self.assertEqual(caught.exception.code,code)
