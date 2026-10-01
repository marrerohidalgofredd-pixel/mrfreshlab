import copy, json, math, sqlite3, tempfile, unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timezone, timedelta
from pathlib import Path
from execution import ExecutionRouter, demo_config, demo_reports, run_demo, validate_config, BinanceExecutor, MT5Executor, FuturesExecutor

def order(**kw):return dict(group='DEMO_GROUP',symbol='NQ',side='LONG',quantity=1,entry=20000,stop=19990,**kw)

class ExecutionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/'ledger.db'
        self.config=demo_config();self.reports=demo_reports();self.router=ExecutionRouter(self.path,self.config,source='DEMO_SYNTHETIC')
    def tearDown(self):self.tmp.cleanup()
    def test_demo_three_accounts_cross_contract_costs(self):
        result=run_demo(self.router,'cycle')
        self.assertEqual(result['open']['status'],'PAPER_FILLED');self.assertEqual(result['close']['status'],'PAPER_CLOSED')
        fills=result['open']['orders'];self.assertEqual([(o['symbol'],o['quantity']) for o in fills],[('NQ',1),('MNQ',2),('MNQ',1)])
        state=self.router.snapshot()
        self.assertAlmostEqual(state['accounts']['DEMO_LEADER']['balance'],50185)
        self.assertAlmostEqual(state['accounts']['DEMO_MICRO_1']['balance'],50036)
        self.assertAlmostEqual(state['accounts']['DEMO_MICRO_2']['balance'],50018)
        self.assertFalse(state['tradesyncer_connected']);self.assertFalse(state['live_orders_enabled'])
        self.assertTrue(all(not a['positions'] for a in state['accounts'].values()))
    def test_idempotent_after_restart_and_no_duplicate_intent(self):
        one=self.router.open(self.reports,order(),'one')
        other=ExecutionRouter(self.path,self.config,source='DEMO_SYNTHETIC')
        replay=other.open(self.reports,order(),'one');self.assertTrue(replay['replayed'])
        self.assertEqual(len(other.snapshot()['events']),1)
        duplicate=other.open(self.reports,order(),'two');self.assertEqual(duplicate['status'],'DENIED')
        self.assertEqual(len(other.snapshot()['accounts']['DEMO_LEADER']['positions']),1)
    def test_same_id_changed_payload_conflicts(self):
        self.router.open(self.reports,order(),'one')
        changed=order();changed['quantity']=2
        with self.assertRaisesRegex(ValueError,'Idempotency'):self.router.open(self.reports,changed,'one')
    def test_kill_persists_and_close_still_allowed(self):
        self.router.open(self.reports,order(),'one');self.router.set_kill(True,'kill')
        other=ExecutionRouter(self.path,self.config,source='DEMO_SYNTHETIC')
        self.assertTrue(other.snapshot()['kill_switch']);self.assertEqual(other.open(self.reports,order(),'two')['status'],'DENIED')
        self.assertEqual(other.close_group('DEMO_GROUP',{'NQ':20010,'MNQ':20010},'close')['status'],'PAPER_CLOSED')
    def test_denied_demo_can_retry_after_kill(self):
        self.router.set_kill(True,'kill');self.assertEqual(run_demo(self.router,'a')['open']['status'],'DENIED')
        self.router.set_kill(False,'unkill');self.assertEqual(run_demo(self.router,'b')['open']['status'],'PAPER_FILLED')
    def test_explicit_risk_approval_required(self):
        for change in [{'allow_trade':False},{'allow_trade':None},{'status':'pending'},{'max_risk_pct':None},{'max_risk_pct':0},{'max_risk_pct':math.nan},{'risk_veto':True}]:
            reports=copy.deepcopy(self.reports);reports['riesgo'].update(change)
            with self.subTest(change=change):self.assertEqual(self.router.preview(reports,order())['status'],'DENIED')
    def test_missing_quorum_and_side_mismatch(self):
        self.assertEqual(self.router.preview({'riesgo':self.reports['riesgo']},order())['status'],'DENIED')
        o=order();o['side']='SHORT';o['stop']=20010
        self.assertEqual(self.router.preview(self.reports,o)['status'],'DENIED')
    def test_unknown_group_symbol_invalid_numbers(self):
        for key,val in [('group','missing'),('symbol','BAD'),('quantity',1.5),('quantity',True),('entry',math.inf),('stop',-1)]:
            o=order();o[key]=val
            with self.subTest(key=key),self.assertRaises(ValueError):self.router.preview(self.reports,o)
    def test_live_stop_tick_rejected(self):
        for key,val in [('live_order',True),('stop',20001),('entry',20000.13)]:
            o=order();o[key]=val
            self.assertEqual(self.router.preview(self.reports,o)['status'],'DENIED')
    def test_all_routes_remain_paper(self):
        for route in ['PAPER','BINANCE','MT5','FUTURES']:
            plan=self.router.preview(self.reports,order(route=route))
            self.assertTrue(all(o['effective_route']=='PAPER' for o in plan['orders']))
        for cls in [BinanceExecutor,MT5Executor,FuturesExecutor]:
            with self.assertRaises(RuntimeError):cls().execute()
    def test_follower_failure_prevents_entire_group(self):
        config=demo_config();config['accounts'][1]['daily_loss_limit']=1
        r=ExecutionRouter(Path(self.tmp.name)/'limited.db',config,source='DEMO_SYNTHETIC')
        self.assertEqual(r.open(self.reports,order(),'x')['status'],'DENIED')
        self.assertTrue(all(a['balance']==50000 and not a['positions'] for a in r.snapshot()['accounts'].values()))
    def test_aggregate_risk_and_contracts(self):
        self.router.open(self.reports,order(),'one')
        reports=copy.deepcopy(self.reports);reports['macro']['reason']='new decision'
        o=order();o['quantity']=2
        result=self.router.preview(reports,o)
        self.assertEqual(result['status'],'DENIED')
        self.assertTrue(any('agregado' in x for x in result['reasons']))
    def test_close_failure_rolls_back_all_accounts(self):
        self.router.open(self.reports,order(),'one');before=self.router.snapshot()
        with self.assertRaises(ValueError):self.router.close_group('DEMO_GROUP',{'NQ':20010},'bad')
        self.assertEqual(before,self.router.snapshot())
    def test_close_idempotent(self):
        self.router.open(self.reports,order(),'open')
        self.router.close_group('DEMO_GROUP',{'NQ':20010,'MNQ':20010},'close');before=self.router.snapshot()
        self.assertTrue(self.router.close_group('DEMO_GROUP',{'NQ':20010,'MNQ':20010},'close')['replayed'])
        self.assertEqual(before,self.router.snapshot())
    def test_changed_config_never_resets_ledger(self):
        config=demo_config();config['accounts'][0]['capital']=100000
        with self.assertRaisesRegex(ValueError,'Configuración'):ExecutionRouter(self.path,config,source='DEMO_SYNTHETIC')
        self.assertEqual(self.router.snapshot()['accounts']['DEMO_LEADER']['balance'],50000)
    def test_config_rejects_cycles_duplicates_unknown_and_fractional_ratio_plan(self):
        for mutation in ['duplicate','unknown','cycle','price','nan']:
            c=demo_config()
            if mutation=='duplicate':c['accounts'].append(c['accounts'][0])
            elif mutation=='unknown':c['groups'][0]['followers'][0]['account']='none'
            elif mutation=='cycle':c['groups'][0]['followers'][0]['account']='DEMO_LEADER'
            elif mutation=='price':c['instruments']['MNQ']['price_family']='OTHER'
            else:c['groups'][0]['followers'][0]['ratio']=math.nan
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):validate_config(c)
        c=demo_config();c['groups'][0]['followers'][0]['ratio']=.5
        r=ExecutionRouter(Path(self.tmp.name)/'ratio.db',c,source='DEMO_SYNTHETIC')
        self.assertEqual(r.preview(self.reports,order())['status'],'DENIED')
    def test_concurrent_duplicate_request_once(self):
        with ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(lambda _:self.router.open(self.reports,order(),'same'),range(3)))
        self.assertEqual(sum(r.get('replayed',False) for r in results),2)
        self.assertEqual(len(self.router.snapshot()['events']),1)
    def test_local_requires_symbol_and_fresh_timestamp(self):
        r=ExecutionRouter(Path(self.tmp.name)/'local.db',self.config)
        self.assertEqual(r.preview(self.reports,order())['status'],'DENIED')
        for report in self.reports.values():report.update(symbol='NQ',as_of=datetime.now(timezone.utc).isoformat())
        self.assertEqual(r.preview(self.reports,order())['status'],'READY')
        self.reports['macro']['as_of']=(datetime.now(timezone.utc)-timedelta(minutes=6)).isoformat()
        self.assertEqual(r.preview(self.reports,order())['status'],'DENIED')
    def test_day_rollover_preserves_peak_and_positions(self):
        self.router.open(self.reports,order(),'one')
        with closing(sqlite3.connect(self.path)) as db:
            state=json.loads(db.execute('SELECT payload FROM ledger').fetchone()[0]);state['day']='2000-01-01'
            db.execute('UPDATE ledger SET payload=?',(json.dumps(state),))
            db.commit()
        self.router.set_kill(True,'kill');s=self.router.snapshot()
        a=s['accounts']['DEMO_LEADER'];self.assertEqual(a['day_start'],a['balance']);self.assertEqual(a['peak_balance'],50000);self.assertEqual(len(a['positions']),1)
    def test_restrictions_and_drawdown(self):
        for key,value in [('enabled',False),('rules_complete',False),('news_blocked',True),('max_drawdown',1),('max_contracts',1),('allowed_symbols',['NQ'])]:
            c=demo_config();c['accounts'][1][key]=value
            r=ExecutionRouter(Path(self.tmp.name)/(key+'.db'),c,source='DEMO_SYNTHETIC')
            with self.subTest(key=key):self.assertEqual(r.preview(self.reports,order())['status'],'DENIED')
    def test_short_and_exit_costs(self):
        for r in self.reports.values():
            if r.get('signal'):r['signal']='SHORT'
        o=order();o.update(side='SHORT',stop=20010)
        self.assertEqual(self.router.open(self.reports,o,'open')['status'],'PAPER_FILLED')
        self.router.close_group('DEMO_GROUP',{'NQ':19990,'MNQ':19990},'close')
        self.assertEqual(self.router.snapshot()['accounts']['DEMO_LEADER']['balance'],50185)
