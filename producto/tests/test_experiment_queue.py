import json,tempfile,unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from experiment_queue import ExperimentQueue
from research_lab import SOURCE
class QueueTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);self.source=self.root/'bars.json'
        self.source.write_text(json.dumps(json.loads(SOURCE.read_text())[:500]));self.q=ExperimentQueue(self.root/'queue.db',self.source)
    def test_bounded_dedup(self):
        self.assertEqual(self.q.create()['added'],12);self.assertEqual(self.q.create()['added'],0);self.assertFalse(self.q.snapshot()['running'])
    def test_pause_resume_persistence(self):
        self.q.create();self.assertFalse(self.q.run_one());self.q.control('start');self.assertTrue(self.q.run_one());self.q.control('pause');self.assertFalse(self.q.run_one())
        q=ExperimentQueue(self.q.path,self.source);self.assertEqual(q.snapshot()['completed'],1);q.control('start');q.run_one();self.assertEqual(q.snapshot()['completed'],2)
    def test_cancel_preserves_completed(self):
        self.q.create();self.q.control('start');self.q.run_one();self.q.control('cancel');s=self.q.snapshot()
        self.assertEqual(s['completed'],1);self.assertEqual(sum(j['state']=='CANCELLED' for j in s['jobs']),11);self.assertEqual(self.q.create()['added'],0)
    def test_results_deterministic(self):
        self.q.create();self.q.control('start');self.q.run_one();a=self.q.snapshot()['jobs'][0]
        other=ExperimentQueue(self.root/'other.db',self.source);other.create();other.control('start');other.run_one();b=other.snapshot()['jobs'][0]
        self.assertEqual(a,b);self.assertEqual(len(a['result']['runs']),4)
        self.assertEqual(a['result']['runs'][0]['end_time'],a['result']['runs'][1]['start_time'])
    def test_failure_retained(self):
        self.q.create();self.q.control('start')
        with patch('experiment_queue.simulate',side_effect=ValueError('Fallo controlado')):self.q.run_one()
        j=self.q.snapshot()['jobs'][0];self.assertEqual(j['state'],'FAILED');self.assertEqual(j['attempts'],1);self.assertIn('Fallo',j['error'])
    def test_concurrent_no_duplicate(self):
        self.q.create();self.q.control('start')
        with ThreadPoolExecutor(2) as pool:list(pool.map(lambda _:self.q.run_one(),range(2)))
        self.assertEqual(self.q.snapshot()['completed'],2);self.assertTrue(all(j['attempts']<=1 for j in self.q.snapshot()['jobs']))
    def test_restart_worker_pauses(self):
        self.q.create();self.q.control('start');self.q.start_worker();self.q.close();self.assertFalse(self.q.snapshot()['running'])
    def test_complete_stops(self):
        self.q.create();self.q.control('start')
        for _ in range(13):self.q.run_one()
        s=self.q.snapshot();self.assertEqual(s['completed'],12);self.assertFalse(s['running']);self.assertFalse(s['orders_enabled'])
    def test_source_change_fails_old_job(self):
        self.q.create();self.source.write_text(self.source.read_text()+' ');q=ExperimentQueue(self.q.path,self.source);q.control('start');q.run_one();self.assertEqual(q.snapshot()['jobs'][0]['state'],'FAILED')
    def test_crash_rolls_back(self):
        self.q.create();self.q.control('start')
        with patch('experiment_queue.simulate',side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):self.q.run_one()
        self.assertEqual(self.q.snapshot()['jobs'][0]['state'],'QUEUED');self.assertEqual(self.q.snapshot()['jobs'][0]['attempts'],0)
