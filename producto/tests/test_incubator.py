import unittest
from incubator import intake, MARKETS


class IncubatorTests(unittest.TestCase):
    def evidence(self):
        return dict(instrument=MARKETS['btc'],start='2021-09-01T00:00:00+00:00',
                    end_exclusive='2026-09-01T00:00:00+00:00',integrity_verified=True,
                    calendar_verified=True,costs_verified=True,product_model_verified=True,
                    dataset_sha256='a'*64,final_independent=False)

    def test_five_years_only_enters_review_and_retains_contamination(self):
        r=intake('btc',self.evidence())
        self.assertEqual(r['status'],'READY_FOR_RESEARCH_REVIEW')
        self.assertEqual(r['windows'][0]['end_exclusive'],'2024-09-01T00:00:00+00:00')
        self.assertTrue(r['final_blockers']);self.assertFalse(r['paper_review_eligible'])
        self.assertFalse(r['live_orders_enabled'])

    def test_four_years_cannot_use_previous_policy(self):
        e=self.evidence();e['start']='2022-09-01T00:00:00+00:00'
        r=intake('btc',e);self.assertIn('LESS_THAN_60_MONTHS',r['blockers']);self.assertEqual(r['windows'],[])

    def test_markets_are_not_interchangeable(self):
        for market in ('gold','nasdaq','sp500'):
            self.assertIn('INSTRUMENT_MISMATCH',intake(market,self.evidence())['blockers'])

    def test_unknowns_and_truthy_strings_do_not_pass(self):
        e=self.evidence();e['calendar_verified']='true';del e['costs_verified']
        r=intake('btc',e);self.assertIn('CALENDAR',r['blockers']);self.assertIn('COSTS',r['blockers'])

    def test_dates_and_hash_fail_closed(self):
        e=self.evidence();e['start']='2021-09-01';e['dataset_sha256']='x'*64
        r=intake('btc',e);self.assertIn('DATES_UNKNOWN',r['blockers']);self.assertIn('DATASET_HASH',r['blockers'])
