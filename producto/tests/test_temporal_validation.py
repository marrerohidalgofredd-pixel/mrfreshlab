import copy
import json
import tempfile
import unittest
from unittest.mock import patch
from datetime import datetime, timezone
from pathlib import Path
from temporal_validation import candidates, plan, run_fold, month_shift, assess, render, validate_candidates
from research_lab import HOUR


def bars(n=600):
    return [dict(time=1609459200000+i*HOUR, open=100+i*.1, high=100.15+i*.1,
                 low=99.95+i*.1, close=100.1+i*.1, volume=10.) for i in range(n)]


class TemporalTests(unittest.TestCase):
    fold = dict(train_start=101, train_end=300, test_start=300, test_end=500)

    def test_short_history_does_not_shorten_protocol(self):
        p = plan(bars())
        self.assertEqual(p['status'], 'EVIDENCIA_INSUFICIENTE')
        self.assertEqual(p['folds'], [])

    def test_calendar_60_months_and_nonoverlapping_windows(self):
        p = plan(bars(1826*24))  # 2021-01-01 to 2026-01-01, including leap day.
        self.assertEqual(p['status'], 'PLAN_TEMPORAL_DISPONIBLE')
        a,b,c = p['windows']
        self.assertEqual(a['end'], b['start'])
        self.assertEqual(b['end'], c['start'])
        self.assertEqual(len(p['folds']), 8)
        for f in p['folds']:
            self.assertEqual(f['train_end'], f['test_start'])
            self.assertLessEqual(f['test_end'], a['end'])
        self.assertEqual(p['folds'][-1]['test_end'], a['end'])
        self.assertEqual(plan(bars(1826*24-1))['status'], 'EVIDENCIA_INSUFICIENTE')
        self.assertEqual(plan(bars(1461*24))['status'], 'EVIDENCIA_INSUFICIENTE')

    def test_calendar_month_end(self):
        dt=datetime(2024,1,31,tzinfo=timezone.utc)
        shifted=month_shift(int(dt.timestamp()*1000),1)
        self.assertEqual(datetime.fromtimestamp(shifted/1000,timezone.utc).day,29)

    def test_selection_unchanged_by_test_prices(self):
        original=bars();changed=copy.deepcopy(original)
        for b in changed[300:]:
            for k in ('open','high','low','close'): b[k]*=.5
        first=run_fold(original,candidates()[:3],self.fold)
        second=run_fold(changed,candidates()[:3],self.fold)
        self.assertIsNotNone(first['decision']['selected'])
        self.assertEqual(first['trials'],second['trials'])
        self.assertEqual(first['decision_sha256'],second['decision_sha256'])
        self.assertNotEqual(first['evaluation'],second['evaluation'])

    def test_future_after_evaluation_cannot_change_any_result(self):
        original=bars();changed=copy.deepcopy(original)
        for b in changed[500:]: b['close']=float('nan')
        self.assertEqual(run_fold(original,candidates()[:1],self.fold),
                         run_fold(changed,candidates()[:1],self.fold))

    def test_flat_windows_close_with_fees_and_no_transferred_position(self):
        x=bars();r=run_fold(x,candidates()[:1],self.fold)
        for trial in r['trials']:
            run=trial['result']
            self.assertEqual(run['open_quantity'],0)
            self.assertLessEqual(max(t['exit_time'] for t in run['trades']),x[300]['time'])
            self.assertEqual(run['trades'][-1]['reason'],'end_of_window')
        e=r['evaluation']
        self.assertEqual(e['open_quantity'],0)
        self.assertEqual(e['initial_cash'],10000)
        self.assertGreaterEqual(min(t['entry_time'] for t in e['trades']),x[300]['time'])
        self.assertGreater(e['fees'],0)
        self.assertAlmostEqual(e['final_equity'],10000+sum(t['pnl'] for t in e['trades']))

    def test_no_positive_candidate_means_abstention(self):
        x=bars()
        for b in x: b.update(open=100.,high=101.,low=99.,close=100.)
        r=run_fold(x,candidates()[:3],self.fold)
        self.assertEqual(r['action'],'NO_OPERAR')
        self.assertIsNone(r['evaluation'])
        self.assertEqual(len(r['trials']),3)

    def test_rejects_overlap_and_bad_boundaries(self):
        for update in [{'train_end':301},{'test_end':700},{'train_start':True},{'train_end':150}]:
            with self.subTest(update=update),self.assertRaises(ValueError):
                run_fold(bars(),candidates()[:1],dict(self.fold,**update))

    def test_candidate_budget_uniqueness_and_bad_config(self):
        duplicate=copy.deepcopy(candidates()[0]);duplicate['id']='different'
        bad=copy.deepcopy(candidates()[0]);bad['config']['fee']=-1
        for items in [[],candidates()+[duplicate],[candidates()[0],duplicate],[bad]]:
            with self.assertRaises(ValueError): validate_candidates(items)

    def test_default_insufficient_report_no_final_and_safe_html(self):
        with tempfile.TemporaryDirectory() as temp:
            f=Path(temp)/'source.json';f.write_text(json.dumps(bars()))
            r=assess(f,run_development=True)
            self.assertEqual(r['fold_results'],[])
            self.assertFalse(r['final_evaluated'])
            self.assertFalse(r['live_orders_enabled'])
            r['source_file']='<script>bad()</script>'
            self.assertNotIn('<script>',render(r))

    def test_orchestration_never_evaluates_reserved_windows(self):
        with tempfile.TemporaryDirectory() as temp:
            f=Path(temp)/'source.json';f.write_text(json.dumps(bars(1826*24)))
            with patch('temporal_validation.run_fold',return_value={'test':'stub'}) as run:
                r=assess(f,run_development=True)
            self.assertEqual(run.call_count,8)
            for call in run.call_args_list:
                self.assertLessEqual(call.args[2]['test_end'],r['plan']['windows'][0]['end'])
            self.assertFalse(r['final_evaluated'])
            self.assertEqual(r['status'],'EVIDENCIA_INSUFICIENTE')
