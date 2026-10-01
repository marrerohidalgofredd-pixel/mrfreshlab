import json
import sqlite3
import tempfile
import threading
import unittest
import zipfile
from datetime import date
from pathlib import Path
from unittest.mock import patch
from urllib.request import urlopen
from research_bridge import LocalResearch
from integration_v010_to_v011 import MrfreshV011
from server_v013 import make_server
from respaldo import snapshot

class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.bridge=LocalResearch(self.root/'inputs',self.root/'audit')
        self.today=date(2026,9,29)
    def tearDown(self): self.tmp.cleanup()
    def macro(self):
        obj={'metadatos':{'fuente':'TEST FIXTURE','fecha_datos':'2026-09-28'},'datos':{'indicadores':[{'nombre':'test','fecha':'2026-09-28','fuente':'fixture','unidad':'puntos','valor':1}]}}
        (self.root/'inputs/macro.json').write_text(json.dumps(obj),encoding='utf-8')
    def test_empty_inbox_does_not_invent_votes(self):
        reports,r=self.bridge.build_reports(self.today)
        s=MrfreshV011(self.root/'memory.db').build_state(reports)
        self.assertEqual(len(reports),10)
        self.assertEqual(r['ready_count'],0)
        self.assertEqual(s['council']['quorum'],0)
        self.assertEqual(s['trade_intent']['action'],'NO_TRADE')
        self.assertFalse(s['risk_gate']['live_orders_enabled'])
    def test_valid_data_and_cache_and_no_auto_memory_approval(self):
        self.macro()
        reports,r=self.bridge.build_reports(self.today)
        self.assertEqual(r['analyses']['macro']['output']['indicadores'][0]['valor'],1)
        self.assertEqual(reports['macro']['status'],'ok')
        self.assertNotIn('signal',reports['macro'])
        with patch('research_bridge.process',side_effect=AssertionError('cache miss')):
            reports2,r2=self.bridge.build_reports(self.today)
        self.assertEqual(reports,reports2)
        self.assertEqual(r,r2)
        s=MrfreshV011(self.root/'memory.db').build_state(reports)
        self.assertEqual(s['memory_network']['counts']['shared_facts'],0)
    def test_invalid_file_removes_previous_result(self):
        self.macro();self.bridge.build_reports(self.today)
        (self.root/'inputs/macro.json').write_text('{broken')
        reports,r=self.bridge.build_reports(self.today)
        self.assertEqual(reports['macro']['status'],'error')
        self.assertIsNone(r['analyses']['macro']['output'])
    def test_restart_does_not_duplicate_audit(self):
        self.macro();_,r=self.bridge.build_reports(self.today)
        other=LocalResearch(self.root/'inputs',self.root/'audit')
        _,second=other.build_reports(self.today)
        self.assertEqual(r['events'],second['events'])
    def test_last_valid_calculation_preserved_after_invalid_input_and_restart(self):
        self.macro();self.bridge.build_reports(self.today)
        files=list((self.root/'audit/results/macro').glob('*.json'))
        self.assertEqual(len(files),1)
        original=files[0].read_bytes()
        (self.root/'inputs/macro.json').write_text('{broken')
        other=LocalResearch(self.root/'inputs',self.root/'audit')
        _,state=other.build_reports(self.today)
        self.assertIsNone(state['analyses']['macro']['output'])
        self.assertEqual(files[0].read_bytes(),original)
    def test_future_metadata_rejected(self):
        self.macro()
        p=self.root/'inputs/macro.json'
        p.write_text(p.read_text().replace('2026-09-28','2030-01-01'))
        _,r=self.bridge.build_reports(self.today)
        self.assertEqual(r['analyses']['macro']['status'],'invalid')
    def test_malformed_nested_input_isolated(self):
        p=self.root/'inputs/macro.json'
        p.write_text(json.dumps({'metadatos':{'fuente':'fixture','fecha_datos':'2026-09-28'},'datos':{'indicadores':[5]}}))
        _,r=self.bridge.build_reports(self.today)
        self.assertEqual(r['analyses']['macro']['status'],'invalid')
        self.assertEqual(len(r['analyses']),10)
    def test_server_local_and_demo_are_explicit(self):
        for mode in ['local','demo']:
            server=make_server(0,self.root/(mode+'.db'),source=mode,input_dir=self.root/'inputs')
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                with urlopen(f'http://127.0.0.1:{server.server_port}/api/state') as response:s=json.load(response)
                self.assertEqual(s['presentation']['source'],'LOCAL_RESEARCH' if mode=='local' else 'DEMO_SYNTHETIC')
                self.assertEqual(s['mode'],'PAPER_ONLY')
                if mode=='local':self.assertEqual(s['council']['quorum'],0)
            finally:
                server.shutdown();server.server_close();thread.join()

class BackupTests(unittest.TestCase):
    def test_snapshot_keeps_sqlite_and_code_and_excludes_recursive_backups(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'project';root.mkdir()
            (root/'hello.txt').write_text('progreso',encoding='utf-8')
            conn=sqlite3.connect(root/'state.db')
            try:
                conn.execute('PRAGMA journal_mode=WAL');conn.execute('CREATE TABLE t (value TEXT)');conn.execute("INSERT INTO t VALUES ('memory')");conn.commit()
                first=snapshot(root)
                second=snapshot(root,release=True)
            finally:conn.close()
            self.assertTrue(first.exists())
            with zipfile.ZipFile(second) as z:
                self.assertFalse(any('/RESPALDOS/' in n or '/dist/' in n for n in z.namelist()))
                self.assertIn('project/CONTINUIDAD/MANIFIESTO_RESPALDO.json',z.namelist())
                restored=Path(tmp)/'restored.db';restored.write_bytes(z.read('project/state.db'))
                db=sqlite3.connect(restored)
                try:self.assertEqual(db.execute('SELECT value FROM t').fetchone()[0],'memory')
                finally:db.close()
                self.assertEqual(z.read('project/hello.txt'),b'progreso')
    def test_failed_snapshot_never_replaces_a_good_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'data.txt').write_text('ok');first=snapshot(root)
            with patch('respaldo.file_bytes',side_effect=OSError('disk failure')):
                with self.assertRaises(OSError):snapshot(root)
            with zipfile.ZipFile(first) as z:self.assertIsNone(z.testzip())
    def test_exported_project_can_be_backed_up_again(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'project';root.mkdir();(root/'test.txt').write_text('state')
            first=snapshot(root)
            restore=Path(tmp)/'restored';restore.mkdir()
            with zipfile.ZipFile(first) as z:z.extractall(restore)
            second=snapshot(restore/'project')
            with zipfile.ZipFile(second) as z:
                names=z.namelist();self.assertEqual(len(names),len(set(names)))
