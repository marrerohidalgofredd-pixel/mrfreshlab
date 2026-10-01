import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
from campaigns import Campaigns
from temporal_validation import candidates
from test_temporal_validation import bars


def fixture_plan(data):
    # Short synthetic fixture for the ledger, not a substitute for the 48-month gate.
    return {'windows':[{'start':101,'end':300,'start_time':'2021-01-01','end_exclusive':'2022-01-01'},
                       {'start':300,'end':400,'start_time':'2022-01-01','end_exclusive':'2023-01-01'},
                       {'start':400,'end':500,'start_time':'2023-01-01','end_exclusive':'2024-01-01'}],
            'folds':[{'train_start':101,'train_end':201,'test_start':201,'test_end':300}]}


class CampaignTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.source=self.root/'bars.json'
        self.source.write_text(json.dumps(bars()))
        self.db=self.root/'campaigns.db';self.store=Campaigns(self.db)
        self.item=candidates()[0]

    def create(self,usage='declared_unused'):
        with patch('campaigns.plan',side_effect=fixture_plan):
            return self.store.create('Test',self.source,'BTCUSDT','Synthetic test fixture',items=[self.item],final_usage=usage)

    def prepare(self,cid):
        self.assertEqual(self.store.run(cid,self.item['id'],'development','dev')['status'],'COMPLETED')
        self.assertEqual(self.store.run(cid,self.item['id'],'validation','val')['status'],'COMPLETED')
        self.store.freeze(cid,self.item['id'],'Test selection before final')

    def test_actual_short_history_blocks_all_runs_and_records_denial(self):
        cid=self.store.create('Short',self.source,'BTCUSDT','Synthetic',items=[self.item])
        with self.assertRaises(ValueError):self.store.run(cid,self.item['id'],'development','x')
        c=self.store.snapshot(cid)['campaigns'][0]
        self.assertEqual(c['status'],'INSUFFICIENT')
        self.assertEqual(c['events'][-1]['kind'],'ACCESS_DENIED')

    def test_reopen_persists_manifest_and_trials(self):
        cid=self.create();r=self.store.run(cid,self.item['id'],'development','dev')
        other=Campaigns(self.db)
        self.assertEqual(other.snapshot(cid)['campaigns'][0]['attempts'][0],r)
        self.assertEqual(other.snapshot(cid)['campaigns'][0]['manifest']['budget'],1)

    def test_budget_and_unknown_candidate(self):
        with self.assertRaises(ValueError):self.store.create('Bad',self.source,'BTC','Source',items=candidates()+[self.item])
        cid=self.create()
        with self.assertRaises(ValueError):self.store.run(cid,'new-rules','development','x')

    def test_final_requires_frozen_candidate_and_prior_validation(self):
        cid=self.create()
        with self.assertRaises(ValueError):self.store.freeze(cid,self.item['id'],'too soon')
        with self.assertRaises(ValueError):self.store.run(cid,self.item['id'],'final','f')
        with self.assertRaises(ValueError):self.store.run(cid,self.item['id'],'validation','v')

    def test_one_shot_final_and_idempotent_result_after_restart(self):
        cid=self.create();self.prepare(cid)
        result=self.store.run(cid,self.item['id'],'final','f')
        self.assertEqual(result['status'],'COMPLETED')
        self.assertEqual(Campaigns(self.db).run(cid,self.item['id'],'final','f'),result)
        with self.assertRaises(ValueError):self.store.run(cid,self.item['id'],'final','f2')
        with self.assertRaises(ValueError):self.store.freeze(cid,self.item['id'],'change')
        with self.assertRaises(ValueError):self.store.run(cid,self.item['id'],'development','new')
        self.assertEqual(self.store.snapshot(cid)['campaigns'][0]['status'],'FINAL_CONSUMED')

    def test_failed_final_still_consumes_access(self):
        cid=self.create();self.prepare(cid)
        with patch('campaigns.simulate',side_effect=RuntimeError('simulated failure')):
            result=self.store.run(cid,self.item['id'],'final','f')
        self.assertEqual(result['status'],'FAILED')
        self.assertIn('simulated failure',result['error'])
        with self.assertRaises(ValueError):self.store.run(cid,self.item['id'],'final','retry')

    def test_crash_leaves_final_spent_and_running_visible(self):
        cid=self.create();self.prepare(cid)
        with patch('campaigns.simulate',side_effect=KeyboardInterrupt),self.assertRaises(KeyboardInterrupt):
            self.store.run(cid,self.item['id'],'final','crash')
        reopened=Campaigns(self.db)
        self.assertEqual(reopened.run(cid,self.item['id'],'final','crash')['status'],'RUNNING')
        with self.assertRaises(ValueError):reopened.run(cid,self.item['id'],'final','retry')

    def test_overlap_other_campaign_even_when_name_changes(self):
        first=self.create();second=self.create()
        self.prepare(first);self.prepare(second)
        self.store.run(first,self.item['id'],'final','f')
        with self.assertRaisesRegex(ValueError,'otra campaña'):self.store.run(second,self.item['id'],'final','f')

    def test_reused_or_unknown_final_never_opens(self):
        for usage in ('reused','unknown'):
            cid=self.create(usage);self.prepare(cid)
            with self.assertRaises(ValueError):self.store.run(cid,self.item['id'],'final','f')

    def test_concurrent_final_only_one_attempt(self):
        cid=self.create();self.prepare(cid)
        def run(key):
            try:return Campaigns(self.db).run(cid,self.item['id'],'final',key)['status']
            except ValueError:return 'DENIED'
        with ThreadPoolExecutor(2) as executor:results=list(executor.map(run,['a','b']))
        self.assertCountEqual(results,['COMPLETED','DENIED'])

    def test_data_tampering_fails_without_resetting_trial(self):
        cid=self.create()
        with self.store.connection() as db:db.execute('UPDATE campaigns SET dataset=? WHERE id=?',('[]',cid))
        self.assertEqual(self.store.run(cid,self.item['id'],'development','d')['status'],'FAILED')
        with self.assertRaises(ValueError):self.store.run(cid,self.item['id'],'development','d2')

    def test_manifest_code_and_request_mismatch(self):
        cid=self.create();self.store.run(cid,self.item['id'],'development','d')
        with self.assertRaises(ValueError):self.store.run(cid,self.item['id'],'validation','d')
        with patch('campaigns.code_hash',return_value='different'),self.assertRaises(ValueError):
            self.store.run(cid,self.item['id'],'validation','v')
        with self.store.connection() as db:db.execute('UPDATE campaigns SET manifest_hash=? WHERE id=?',('tampered',cid))
        with self.assertRaises(ValueError):self.store.run(cid,self.item['id'],'validation','v')

    def test_snapshot_does_not_expose_raw_candles(self):
        cid=self.create();c=self.store.snapshot(cid)['campaigns'][0]
        self.assertNotIn('dataset',c)
        self.assertNotIn('open',json.dumps(c))
