import unittest
from campaign_gap import POLICY_60, gap_plan
from test_temporal_validation import bars
import test_campaign_gap as legacy
from unittest.mock import patch
from test_campaigns import fixture_plan
from research_gap import simulate


class FiveYearPlanTests(unittest.TestCase):
    def test_partial_last_bar_cannot_manufacture_window_close(self):
        data = bars()
        r = simulate(data, 'trend', 101, 130, partial_times=[data[129]['time']])
        self.assertIsNone(r['return_pct'])
        self.assertFalse(any(t['reason'] == 'end_of_window' for t in r['trades']))

    def test_partial_entry_bar_does_not_silently_skip_a_trade(self):
        data = bars()
        r = simulate(data, 'trend', 101, 400, partial_times=[data[101]['time']])
        self.assertIsNone(r['return_pct'])
        self.assertEqual(r['trades'], [])

    def test_four_years_do_not_open_diagnostic_windows(self):
        self.assertEqual(gap_plan(bars(1461*24), POLICY_60)['windows'], [])

    def test_gap_uses_actual_timestamp_and_keeps_three_year_development(self):
        data = bars(1826*24)
        del data[130:132]
        plan = gap_plan(data, POLICY_60)
        self.assertEqual(plan['protocol'], POLICY_60)
        self.assertEqual(plan['windows'][0]['end_exclusive'], '2024-01-01T00:00:00+00:00')
        boundary = plan['windows'][0]['end']
        self.assertEqual(data[boundary]['time'], 1704067200000)
        self.assertEqual(plan['windows'][-1]['end'], len(data))


class FiveYearCampaignTests(legacy.IntegratedGapTests):
    def setUp(self):
        super().setUp()
        self.policy['id'] = POLICY_60

    def create(self):
        def schedule(data, *_):
            result = fixture_plan(data)
            result['protocol'] = POLICY_60
            return result
        with patch('campaign_gap.gap_plan', side_effect=schedule):
            return self.store.create('Gap60', self.source, 'BTC', 'Synthetic',
                                     items=[self.item], gap_policy=self.policy, final_usage='declared_unused')
