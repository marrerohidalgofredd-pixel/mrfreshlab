import copy,unittest
from research_lab import simulate as legacy,Config,HOUR
from research_gap import simulate,opinions,validate
from test_temporal_validation import bars

class GapTests(unittest.TestCase):
    def gap(self):
        data=bars()
        for b in data[130:]:b['time']+=HOUR
        return data

    def test_contiguous_results_match_legacy(self):
        data=bars();a=legacy(data,'trend',101,400);b=simulate(data,'trend',101,400)
        for key in a:self.assertEqual(a[key],b[key],key)

    def test_open_position_blocks_without_imaginary_fill(self):
        data=self.gap();r=simulate(data,'trend',101,400)
        self.assertEqual(r['status'],'INCOMPLETE_OPEN_POSITION')
        self.assertIsNone(r['return_pct']);self.assertIsNone(r['final_equity'])
        self.assertGreater(r['open_quantity'],0)
        self.assertEqual(r['end_time'],data[129]['time']+HOUR)
        self.assertFalse(any(t['reason']=='end_of_window' for t in r['trades']))

    def test_flat_resume_waits_for_101_consecutive_bars(self):
        data=self.gap();r=simulate(data,'trend',130,400)
        self.assertGreater(len(r['trades']),0)
        self.assertEqual(r['trades'][0]['entry_index'],231)
        self.assertEqual(r['incidents'][0]['action'],'RESET_WARMUP')

    def test_partial_bar_resets_indicators_and_blocks_open_position(self):
        data=bars();partial=[data[129]['time']]
        r=simulate(data,'trend',101,400,partial_times=partial)
        self.assertEqual(r['status'],'INCOMPLETE_OPEN_POSITION')
        self.assertEqual(opinions(data,229,partial)['trend'],0)
        self.assertEqual(opinions(data,230,partial)['trend'],1)

    def test_future_prices_do_not_change_pre_gap_trades(self):
        a=self.gap();b=copy.deepcopy(a)
        for bar in b[130:]:
            for key in ('open','high','low','close'):bar[key]*=10
        self.assertEqual(simulate(a,'trend',101,400),simulate(b,'trend',101,400))

    def test_duplicates_invalid_and_future_rejected(self):
        for mutate in (lambda b:b[130].update(time=b[129]['time']),lambda b:b[5].update(volume=True),lambda b:b[-1].update(time=999999999*HOUR)):
            data=bars();mutate(data)
            with self.assertRaises(ValueError):validate(data)

    def test_external_signals_cannot_bypass_warmup(self):
        with self.assertRaises(ValueError):simulate(self.gap(),'trend',101,400,signals=[])

    def test_original_data_preserved_and_no_approval(self):
        data=self.gap();original=copy.deepcopy(data);r=simulate(data,'trend',130,400)
        self.assertEqual(data,original);self.assertFalse(r['eligible_for_approval'])
