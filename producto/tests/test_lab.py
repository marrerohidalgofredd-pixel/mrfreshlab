import copy, math, tempfile, unittest
from pathlib import Path
from research_lab import HOUR, Config, validate, opinions, simulate, daily, build_lab

def bars(n=240):
    return [dict(time=(1609459200000+i*HOUR),open=100.,high=102.,low=99.,close=101.,volume=100.) for i in range(n)]

class LabTests(unittest.TestCase):
    def test_rejects_gaps_duplicates_invalid_future(self):
        for key,value in [('time',1609459200000),('close',math.nan),('low',-1),('volume',-1),('time',9999999999999999)]:
            with self.subTest(key=key,value=value):
                x=bars();x[4][key]=value
                with self.assertRaises(ValueError):validate(x)
    def test_no_future_leak(self):
        x=bars();before=opinions(x,110)
        for c in x[111:]:c['close']=999
        self.assertEqual(before,opinions(x,110))
    def test_next_bar_entry_costs_and_reconciliation(self):
        x=bars();signals=[dict(trend=0,atr=2) for _ in x];signals[100]['trend']=1;signals[102]['trend']=-1
        r=simulate(x,'trend',101,105,signals=signals)
        t=r['trades'][0]
        self.assertEqual(t['signal_time'],x[100]['time']);self.assertEqual(t['entry_time'],x[101]['time'])
        self.assertGreater(t['entry_price'],100);self.assertLess(t['exit_price'],100)
        self.assertAlmostEqual(r['final_equity'],10000+sum(t['pnl'] for t in r['trades']))
        self.assertGreater(r['fees'],0);self.assertEqual(r['open_quantity'],0)
    def test_gap_stop_fills_at_gap(self):
        x=bars();x[102].update(open=90,low=89,high=92,close=91)
        sig=[dict(trend=0,atr=2) for _ in x];sig[100]['trend']=1
        r=simulate(x,'trend',101,104,signals=sig)
        self.assertEqual(r['trades'][0]['reason'],'gap_stop');self.assertLess(r['trades'][0]['exit_price'],90)
    def test_stop_risk_includes_costs(self):
        x=bars();x[101]['low']=90
        sig=[dict(trend=0,atr=1) for _ in x];sig[100]['trend']=1
        r=simulate(x,'trend',101,104,signals=sig,config=Config(max_exposure=1,risk_per_trade=.001))
        self.assertAlmostEqual(r['trades'][0]['pnl'],-10,places=7)
    def test_invalid_config(self):
        for config in [Config(initial_cash=math.inf),Config(stop_atr=math.nan),Config(max_holding_bars=1.5),Config(fee=True)]:
            with self.assertRaises(ValueError):simulate(bars(),'trend',101,110,config=config)
    def test_daily_excludes_partial_days(self):
        self.assertEqual(len(daily(bars(241))),10)
    def test_end_close_timestamp(self):
        x=bars();sig=[dict(trend=1,atr=2) for _ in x]
        r=simulate(x,'trend',101,104,signals=sig)
        self.assertEqual(r['trades'][-1]['exit_time'],x[103]['time']+HOUR)
    def test_build_minimum_and_export(self):
        import json
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'source.json';p.write_text(json.dumps(bars()))
            r=build_lab(p,Path(d)/'out')
            self.assertEqual(len(r['runs']),16);self.assertEqual(r['technical']['status'],'pending')
            self.assertTrue((Path(d)/'out/operaciones.csv').exists())
            p.write_text(json.dumps(bars(201)))
            with self.assertRaises(ValueError):build_lab(p)
