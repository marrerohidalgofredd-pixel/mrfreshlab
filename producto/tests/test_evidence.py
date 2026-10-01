import hashlib,io,json,sqlite3,subprocess,sys,tempfile,unittest,zipfile
from contextlib import closing
from pathlib import Path
from experiment_queue import ExperimentQueue,dump
from evidence_export import export_bundle
from research_lab import SOURCE
from robustness import Robustness
from strategy_catalog_v020 import Catalog

class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name)
        src=self.p/'bars.json';src.write_text(json.dumps(json.loads(SOURCE.read_text())[:800]))
        self.q=ExperimentQueue(self.p/'q.db',src);self.q.create();self.identity=self.q.snapshot()['jobs'][0]['id']
    def completed(self):self.q.control('start');self.q.run_one()
    def test_pending_and_invalid_blocked(self):
        for identity in (self.identity,'../file','x'*64):
            with self.assertRaises(ValueError):export_bundle(self.q,identity)
    def test_standalone_reproduction_and_no_mutation(self):
        self.completed();before=self.q.snapshot();data=export_bundle(self.q,self.identity)
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            self.assertIsNone(z.testzip());manifest=json.loads(z.read('manifest.json'))
            for name,h in manifest['files'].items():self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(),h)
            z.extractall(self.p/'extract');runs=json.loads(z.read('runs.json'));self.assertEqual(len(runs),4)
            for run in runs:
                self.assertEqual(len(run['trades']),run['closed_trades']);self.assertEqual(run['equity'][-1]['equity'],run['final_equity'])
                self.assertTrue(all(s['available_at']<=s['execution_bar_open_time'] for s in run['signals']))
        result=subprocess.run([sys.executable,'-X','utf8','evidence_replay.py'],cwd=self.p/'extract',capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr);self.assertTrue(json.loads(result.stdout)['verified']);self.assertEqual(self.q.snapshot(),before)
        (self.p/'extract'/'dataset.json').write_text('[]')
        result=subprocess.run([sys.executable,'-X','utf8','evidence_replay.py'],cwd=self.p/'extract',capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0);self.assertIn('Integridad',result.stderr)
    def test_source_change_blocked(self):
        self.completed();self.q.raw=b'[]'
        with self.assertRaises(ValueError):export_bundle(self.q,self.identity)
    def test_metrics_mismatch_blocked(self):
        self.completed();job=self.q.snapshot()['jobs'][0];job['result']['runs'][0]['return_pct']+=1
        with closing(sqlite3.connect(self.q.path)) as db:db.execute('UPDATE jobs SET payload=? WHERE id=?',(dump(job),self.identity));db.commit()
        with self.assertRaisesRegex(ValueError,'métricas'):export_bundle(self.q,self.identity)
    def test_engine_mismatch_blocked(self):
        self.completed();job=self.q.snapshot()['jobs'][0];job['config']['engine_hash']='0'*64
        with closing(sqlite3.connect(self.q.path)) as db:db.execute('UPDATE jobs SET payload=? WHERE id=?',(dump(job),self.identity));db.commit()
        with self.assertRaisesRegex(ValueError,'motor'):export_bundle(self.q,self.identity)
    def test_decision_history_not_limited_to_ui(self):
        self.completed();catalog=Catalog(self.p/'c.db');r=Robustness(self.q,catalog);r.calculate(self.identity);cid=r.promote(self.identity,'Evidencia de prueba')['id']
        with closing(sqlite3.connect(catalog.path)) as db:
            for i in range(105):db.execute('INSERT INTO history(strategy_id,at,state,reason) VALUES(?,?,?,?)',(cid,'2026-09-30','CANDIDATA','Auditoría '+str(i)))
            db.commit()
        with zipfile.ZipFile(io.BytesIO(export_bundle(self.q,self.identity,catalog))) as z:
            decisions=json.loads(z.read('decisions.json'));self.assertEqual(len(decisions['catalog_events']),106);self.assertEqual(len(decisions['catalog_items']),1)
