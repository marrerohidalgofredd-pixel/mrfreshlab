import copy,json,sqlite3,tempfile,threading,unittest
from contextlib import closing
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from paper_cycle import PaperCycle,analyze,SOURCE,FEE,SLIP
from server_v017 import make_server

class CycleTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.source=self.root/'bars.json';self.bars=json.loads(SOURCE.read_text())[:700];self.source.write_text(json.dumps(self.bars))
        self.c=PaperCycle(self.root/'cycle.db',self.source)
    def test_no_future(self):
        before=analyze(self.bars,200);changed=copy.deepcopy(self.bars)
        for b in changed[201:]:b['close']*=2
        self.assertEqual(before,analyze(changed,200))
    def test_restart_idempotency(self):
        r=self.c.advance(24,'one');again=PaperCycle(self.c.path,self.source).advance(24,'one')
        self.assertTrue(again.pop('replayed'));self.assertEqual(r,again)
        with self.assertRaises(ValueError):self.c.advance(1,'one')
        self.assertEqual(self.c.snapshot()['cursor'],224)
    def test_concurrent_request(self):
        with ThreadPoolExecutor(2) as pool:results=list(pool.map(lambda _:self.c.advance(24,'same'),range(2)))
        self.assertEqual(self.c.snapshot()['cursor'],224);self.assertEqual(sum(bool(r.get('replayed')) for r in results),1)
    def test_completed_ledger(self):
        for i in range(3):self.c.advance(168,str(i))
        s=self.c.snapshot();self.assertTrue(s['finished']);self.assertIsNone(s['position']);self.assertGreater(s['closed_trades'],0)
        self.assertAlmostEqual(s['cash'],10000+s['net_pnl'],places=7)
        with closing(sqlite3.connect(self.c.path)) as db:trades=[json.loads(r[0]) for r in db.execute('SELECT payload FROM experience')]
        self.assertEqual(len(trades),s['closed_trades']);self.assertAlmostEqual(sum(t['net_pnl'] for t in trades),s['net_pnl'])
        for t in trades:
            self.assertEqual(t['signal_bar_index']+1,t['entry_bar_index'])
            self.assertAlmostEqual(t['net_pnl'],t['quantity']*t['exit_price']*(1-FEE)-t['cost'])
            self.assertFalse(any(r['causal_claim'] for r in t['rule_outcomes'].values()))
        self.assertEqual(self.c.advance(1,'after')['steps'],0)
    def test_kill_persists(self):
        self.c.kill(True);self.c.advance(168,'blocked');s=PaperCycle(self.c.path,self.source).snapshot()
        self.assertTrue(s['kill_switch']);self.assertEqual(s['closed_trades'],0);self.assertIsNone(s['position']);self.assertFalse(s['last_risk']['allow_trade'])
    def open_position(self):
        for i in range(300):
            self.c.advance(1,f'find-{i}');s=self.c.snapshot()
            if s['position']:return s
        self.fail('No position found')
    def test_gap_fills_at_open_not_stop(self):
        s=self.open_position();bar=self.c.candles[s['cursor']];bar['open']=s['position']['stop']*.9
        self.c.advance(1,'gap');trade=self.c.snapshot()['last_trade']
        self.assertEqual(trade['reason'],'gap_stop');self.assertAlmostEqual(trade['exit_price'],bar['open']*(1-SLIP))
    def test_kill_closes_next_bar_without_reentry(self):
        s=self.open_position();bar=self.c.candles[s['cursor']];bar['open']=s['position']['stop']*1.01
        self.c.kill(True);self.assertIsNotNone(self.c.snapshot()['position']);self.c.advance(1,'kill-close');after=self.c.snapshot()
        self.assertIsNone(after['position']);self.assertEqual(after['last_trade']['reason'],'kill_switch')
    def test_changed_source_rejected(self):
        self.source.write_text(json.dumps(self.bars,indent=1))
        with self.assertRaises(ValueError):PaperCycle(self.c.path,self.source)
    def test_limits(self):
        for n in (True,0,169,1.1):
            with self.assertRaises(ValueError):self.c.advance(n,'bad')
        self.assertEqual(self.c.snapshot()['cursor'],200)
    def test_transaction_rollback(self):
        original=self.c._step
        def fail(db,s):original(db,s);raise RuntimeError('injected')
        self.c._step=fail
        with self.assertRaises(RuntimeError):self.c.advance(2,'failed')
        s=self.c.snapshot();self.assertEqual(s['cursor'],200);self.assertEqual(s['events'],[])

class ServerCycleTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);p=Path(self.tmp.name)
        self.server=make_server(0,p/'memory.db',input_dir=p/'inputs');self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.addCleanup(self.stop);self.base=f'http://127.0.0.1:{self.server.server_port}'
    def stop(self):self.server.shutdown();self.server.server_close();self.thread.join()
    def get(self,path):
        with urlopen(self.base+path) as r:return json.load(r)
    def test_routes_and_token(self):
        self.assertEqual(self.get('/health')['version'],'0.17');self.assertEqual(self.get('/api/cycle')['cursor'],200)
        with urlopen(self.base+'/ciclo') as r:self.assertIn(b'cycle.js',r.read())
        data=json.dumps({'source':'local','steps':24,'request_id':'http'}).encode()
        req=Request(self.base+'/api/cycle/advance',data=data,headers={'Content-Type':'application/json'})
        with self.assertRaises(HTTPError) as exc:urlopen(req)
        self.assertEqual(exc.exception.code,403)
        req.add_header('X-MRFRESH-Token',self.get('/api/execution')['csrf_token'])
        with urlopen(req) as r:self.assertEqual(json.load(r)['steps'],24)
        self.assertEqual(self.get('/api/cycle')['cursor'],224)

if __name__=='__main__':unittest.main()
