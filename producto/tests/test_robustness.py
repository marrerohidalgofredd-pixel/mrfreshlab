import json,tempfile,unittest
from pathlib import Path
from experiment_queue import ExperimentQueue
from strategy_catalog_v020 import Catalog
from robustness import Robustness,bootstrap
from research_lab import SOURCE
class RobustTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);p=Path(self.tmp.name);src=p/'bars.json';src.write_text(json.dumps(json.loads(SOURCE.read_text())[:800]))
        self.q=ExperimentQueue(p/'q.db',src);self.c=Catalog(p/'c.db');self.r=Robustness(self.q,self.c);self.q.create();self.id=self.q.snapshot()['jobs'][0]['id']
    def calculate(self):self.q.control('start');self.q.run_one();return self.r.calculate(self.id)
    def test_pending_rejected(self):
        with self.assertRaises(ValueError):self.r.calculate(self.id)
    def test_report_reproducible_cached(self):
        first=self.calculate();self.assertEqual(first,self.r.calculate(self.id));self.assertEqual(len(self.r.snapshot()),1)
    def test_windows_contiguous_and_holdout_only(self):
        report=self.calculate();windows=report['windows'];original=self.q.snapshot()['jobs'][0]['result']['runs'][1]
        self.assertEqual(windows[0]['start_time'],original['start_time']);self.assertEqual(windows[-1]['end_time'],original['end_time'])
        self.assertTrue(all(a['end_time']==b['start_time'] for a,b in zip(windows,windows[1:])))
    def test_explicit_report_and_reason_required(self):
        self.q.control('start');self.q.run_one()
        with self.assertRaises(ValueError):self.r.promote(self.id,'Revisado')
        self.r.calculate(self.id)
        with self.assertRaises(ValueError):self.r.promote(self.id,'')
    def test_promotion_deduplicates_and_preserves_provenance(self):
        report=self.calculate();a=self.r.promote(self.id,'Revisado para investigación');b=self.r.promote(self.id,'Reintento')
        self.assertTrue(a['added']);self.assertFalse(b['added']);item=self.c.snapshot()['items'][0]
        self.assertEqual(item['state'],'CANDIDATA');self.assertEqual(item['evidence']['robustness'],report);self.assertFalse(item['execution_linked'])
    def test_catalog_cannot_skip_robustness(self):
        self.calculate();added=self.r.promote(self.id,'Revisión completa')
        result=self.c.act(added['id'],'evaluate',0,'Evaluar todas las pruebas','one');item=self.c.snapshot()['items'][0]
        self.assertEqual(len(item['review']['checks']),12)
        if not all(c['passed'] for c in item['review']['checks']):
            self.assertEqual(result['state'],'RECHAZADA')
            with self.assertRaises(ValueError):self.c.act(added['id'],'approve',1,'Forzar aprobación','two')
    def test_source_change_blocks(self):
        self.calculate();self.q.hash='f'*64
        with self.assertRaises(ValueError):self.r.promote(self.id,'Revisado')
    def test_bootstrap_seed_and_empty(self):
        self.assertEqual(bootstrap([100,-40,20],12),bootstrap([100,-40,20],12));self.assertEqual(bootstrap([],12)['status'],'INSUFFICIENT')
    def test_constant_sample_known(self):
        r=bootstrap([100]*10,1);self.assertAlmostEqual(r['return_p05_pct'],10);self.assertEqual(r['drawdown_p95_pct'],0)
