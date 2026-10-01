import copy,json,tempfile,unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from strategy_catalog import Catalog
from office_replay import replay_world

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.path=Path(self.tmp.name)/'catalog.db';self.c=Catalog(self.path)
        self.lab=json.loads((Path(__file__).resolve().parents[1]/'data/laboratorio/resultados.json').read_text(encoding='utf-8'))
        self.c.import_lab(self.lab,'a'*64);self.item=self.c.snapshot()['items'][0]
    def act(self,action,revision=0,request='one'):
        return self.c.act(self.item['id'],action,revision,'Revisión de evidencia',request)
    def test_import_stable_and_restart(self):
        self.c.import_lab(self.lab,'a'*64);self.assertEqual(len(Catalog(self.path).snapshot()['items']),4)
    def test_new_engine_preserves_versions(self):
        self.c.import_lab(self.lab,'b'*64);self.assertEqual(len(self.c.snapshot()['items']),8)
    def test_cannot_approve_candidate(self):
        with self.assertRaises(ValueError):self.act('approve')
        self.assertEqual(self.c.snapshot()['items'][0]['state'],'CANDIDATA')
    def test_evaluation_persists_and_idempotent(self):
        first=self.act('evaluate');self.assertIn(first['state'],('RECHAZADA','LISTA_REVISION'))
        self.assertTrue(self.act('evaluate')['replayed']);self.assertEqual(Catalog(self.path).snapshot()['items'][0]['revision'],1)
        with self.assertRaises(ValueError):self.act('retire',0,'two')
    def test_retire_terminal(self):
        self.act('retire')
        with self.assertRaises(ValueError):self.act('evaluate',1,'two')
    def test_request_conflict(self):
        self.act('evaluate')
        with self.assertRaises(ValueError):self.act('retire',1)
    def test_concurrent_same_request(self):
        with ThreadPoolExecutor(2) as pool:results=list(pool.map(lambda _:self.act('evaluate'),range(2)))
        self.assertEqual(sum(bool(r.get('replayed')) for r in results),1)
    def test_bad_evidence_atomic(self):
        bad=copy.deepcopy(self.lab);bad['runs'][-1]['return_pct']=float('nan')
        with self.assertRaises(ValueError):self.c.import_lab(bad,'b'*64)
        self.assertEqual(len(self.c.snapshot()['items']),4)
    def test_approval_pause_resume(self):
        good=copy.deepcopy(self.lab)
        for r in good['runs']:r.update(return_pct=2,max_drawdown_close_pct=3,closed_trades=30,risk_blocked=False)
        self.c.import_lab(good,'c'*64);self.item=self.c.snapshot()['items'][4]
        self.assertEqual(self.act('evaluate')['state'],'LISTA_REVISION')
        self.assertEqual(self.act('approve',1,'two')['state'],'APROBADA_PAPER')
        self.assertEqual(self.act('pause',2,'three')['state'],'PAUSADA')
        self.assertFalse(self.act('resume',3,'four')['execution_linked'])
    def test_replay_separate(self):
        local={'rooms':[{'id':k,'ready':False} for k in ('laboratorio','consejo','riesgo','ejecucion','experiencia','brokers')],'staff':[{'key':'macro','occupied':True}]}
        original=copy.deepcopy(local);cycle={'last_decision':{},'last_risk':{},'position':None,'closed_trades':2}
        world=replay_world(local,cycle,self.c.snapshot());self.assertEqual(local,original);self.assertEqual(world['occupied_desks'],0)
        self.assertTrue(next(r for r in world['rooms'] if r['id']=='experiencia')['ready'])
        self.assertFalse(next(r for r in world['rooms'] if r['id']=='brokers')['ready'])

if __name__=='__main__':unittest.main()
