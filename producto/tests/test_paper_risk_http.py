import json
import tempfile
import threading
import time
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from unittest.mock import patch
from server_v031 import make_server
from test_paper_sizing import scenario
from paper_risk_service import PaperRiskService


class PaperRiskHttpTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.server = make_server(0, self.root/'memory.db', input_dir=self.root/'inputs')
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f'http://127.0.0.1:{self.server.server_port}'
        self.token = self.get('/api/execution')['csrf_token']

    def tearDown(self):
        self.server.shutdown(); self.server.server_close(); self.thread.join(); self.tmp.cleanup()

    def get(self, route='/api/paper-risk'):
        with urlopen(self.url+route) as r: return json.load(r)

    def post(self, action, body=None, token=True):
        headers = {'Content-Type':'application/json'}
        if token: headers['X-MRFRESH-Token'] = self.token
        payload = {'source':'local', **(body or {})}
        with urlopen(Request(self.url+'/api/paper-risk/'+action,
                            data=json.dumps(payload).encode(), headers=headers)) as r:
            return json.load(r)

    def sample(self):
        s = scenario()
        for block in ('market','costs','fx'): s[block]['as_of_ms'] = int(time.time()*1000)
        return s

    def test_service_roundtrip_persists_loss_and_retry(self):
        self.assertEqual(self.get()['state'], 'NOT_INITIALIZED')
        self.assertFalse((self.root/'paper_risk_scenarios.db').exists())
        self.post('initialize')
        body = {'request_id':'a','scenario':self.sample()}
        r = self.post('run-scenario',body)
        self.assertEqual(r['state'],'SETTLED')
        self.assertLess(r['realized_equity_cents'],5000)
        self.assertFalse(r['execution_eligible'])
        self.assertEqual(r['reserved_cash_cents'],0)
        self.assertFalse(self.post('run-scenario',body)['changed'])
        self.assertEqual(PaperRiskService(self.root).snapshot()['realized_equity_cents'],r['realized_equity_cents'])
        self.assertEqual(self.post('initialize')['realized_equity_cents'],r['realized_equity_cents'])

    def test_guards_and_stale_data_leave_budget_intact(self):
        with self.assertRaises(HTTPError) as e: self.post('initialize',token=False)
        self.assertEqual(e.exception.code,403)
        with self.assertRaises(HTTPError): self.post('initialize',{'source':'demo'})
        self.post('initialize')
        r = self.post('run-scenario',{'request_id':'old','scenario':scenario()})
        self.assertEqual(r['state'],'BLOCKED')
        self.assertEqual(self.get()['realized_equity_cents'],5000)

    def test_crash_between_reservation_and_settlement_recovers_once(self):
        self.post('initialize')
        body={'request_id':'interrupted','scenario':self.sample()}
        with patch('paper_risk_service.book.settle_simulation',side_effect=RuntimeError('fault')):
            with self.assertRaises(HTTPError): self.post('run-scenario',body)
        self.assertGreater(self.get()['reserved_risk_cents'],0)
        r=self.post('run-scenario',body)
        self.assertEqual(r['state'],'SETTLED')
        self.assertFalse(self.post('run-scenario',body)['changed'])

    def test_corrupt_book_returns_unavailable_without_reset(self):
        p=self.root/'paper_risk_scenarios.db';p.write_bytes(b'broken')
        with self.assertRaises(HTTPError) as e:self.get()
        self.assertEqual(e.exception.code,503)
        with self.assertRaises(HTTPError):self.post('initialize')
        self.assertEqual(p.read_bytes(),b'broken')
