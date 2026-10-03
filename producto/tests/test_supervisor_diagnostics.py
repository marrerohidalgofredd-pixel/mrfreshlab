import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

from btc_capture import Capture
from btc_supervisor import DiagnosticError, SessionDiagnostics, instrument, run_session, write_json
from test_btc_supervisor import metadata


class SupervisorDiagnosticsTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.directory=Path(self.tmp.name)/'current_btc';self.directory.mkdir()
        self.capture=Capture(self.directory/'observations.db')
        write_json(self.directory/'instrument.json',instrument(metadata(),60001))
        self.hook=SessionDiagnostics(self.directory,clock=lambda:60002)

    def fetch(self,route,params=None):
        if route=='time':return {'serverTime':60001}
        return [[0,'10','12','8','10','2',59999,'20',1,'1','10','0']]

    def test_capture_runs_diagnosis_automatically_and_stops_cleanly(self):
        result=run_session(self.capture,self.fetch,cycles=2,clock=lambda:60001,
                           wait=lambda _:False,on_update=self.hook)
        self.assertEqual(result['state'],'STOPPED')
        self.assertFalse(result['diagnostic']['paper_ready'])
        self.assertFalse(result['diagnostic']['changed'])
        report=json.loads(self.hook.output.read_text())
        self.assertTrue(report['data_ready'])
        self.assertIn('COST_MODEL',report['blockers'])
        self.assertEqual(json.loads((self.directory/'session.json').read_text())['state'],'STOPPED')

    def test_no_duplicate_change_record_and_failure_records_transition(self):
        run_session(self.capture,self.fetch,cycles=1,clock=lambda:60001,on_update=self.hook)
        alert=self.hook.output.parent/'last_change.json';before=alert.read_bytes()
        self.hook({'state':'RUNNING'})
        self.assertEqual(alert.read_bytes(),before)
        def offline(*args):raise URLError('offline')
        run_session(self.capture,offline,cycles=1,clock=lambda:60001,on_update=self.hook)
        self.assertIn('CURRENT_DATA',json.loads(alert.read_text())['blockers'])
        self.assertNotEqual(alert.read_bytes(),before)

    def test_diagnostic_storage_failure_stops_before_another_poll(self):
        calls=[]
        def fetch(*args):calls.append(args);return self.fetch(*args)
        with patch('paper_readiness.persist',side_effect=OSError('disk full')):
            with self.assertRaises(DiagnosticError):
                run_session(self.capture,fetch,cycles=5,clock=lambda:60001,on_update=self.hook,
                            wait=lambda _:self.fail('Must stop before wait'))
        self.assertEqual(len(calls),2)
        saved=json.loads((self.directory/'session.json').read_text())
        self.assertEqual(saved['reason'],'DIAGNOSTIC_ERROR')
        self.assertFalse(saved['diagnostic']['paper_ready'])

    def test_setup_failure_is_visible_without_metadata(self):
        (self.directory/'instrument.json').unlink()
        self.hook({'state':'STOPPED','reason':'SETUP_OR_STORAGE_ERROR'})
        self.assertIn('INSTRUMENT_METADATA',json.loads(self.hook.output.read_text())['blockers'])
