import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from campaigns import Campaigns
from campaign_gap import POLICY,gap_plan,validate_policy
from test_campaigns import fixture_plan
from test_temporal_validation import bars
from temporal_validation import candidates

class IntegratedGapTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.source=self.root/'source.json'
        self.data=bars();self.data.pop(130)
        self.source.write_text(json.dumps(self.data))
        self.store=Campaigns(self.root/'ledger.db');self.item=candidates()[0]
        self.policy={'id':POLICY,'partial_times':[],'source_manifest_sha256':'a'*64}

    def create(self):
        with patch('campaign_gap.gap_plan',side_effect=fixture_plan):
            return self.store.create('Gap',self.source,'BTC','Synthetic',items=[self.item],gap_policy=self.policy,final_usage='declared_unused')

    def test_incomplete_is_persistent_and_cannot_validate_or_freeze(self):
        cid=self.create();r=self.store.run(cid,self.item['id'],'development','d')
        self.assertEqual(r['status'],'INCOMPLETE');self.assertIsNone(r['result']['return_pct'])
        self.assertEqual(Campaigns(self.root/'ledger.db').run(cid,self.item['id'],'development','d'),r)
        with self.assertRaises(ValueError):self.store.run(cid,self.item['id'],'validation','v')
        with self.assertRaises(ValueError):self.store.freeze(cid,self.item['id'],'force')

    def test_gap_policy_never_opens_final_even_if_claimed_unused(self):
        cid=self.create()
        with self.assertRaisesRegex(ValueError,'diagnóstico'):self.store.run(cid,self.item['id'],'final','f')
        self.assertEqual(self.store.snapshot(cid)['campaigns'][0]['events'][-1]['kind'],'ACCESS_DENIED')

    def test_completed_gap_diagnostic_can_validate_but_not_freeze(self):
        self.item=next(i for i in candidates() if i['strategy']=='reversion')
        cid=self.create()
        self.assertEqual(self.store.run(cid,self.item['id'],'development','d')['status'],'COMPLETED')
        self.assertEqual(self.store.run(cid,self.item['id'],'validation','v')['status'],'COMPLETED')
        with self.assertRaises(ValueError):self.store.freeze(cid,self.item['id'],'force')

    def test_calendar_indices_follow_real_timestamps_not_missing_bars(self):
        data=bars(1461*24);missing=data.pop(130)
        plan=gap_plan(data);boundary=plan['windows'][0]['end']
        self.assertEqual(data[boundary]['time'],1672531200000) # 2023-01-01
        self.assertEqual(plan['windows'][-1]['end'],len(data))
        self.assertNotIn(missing['time'],[b['time'] for b in data])

    def test_invalid_partial_metadata_rejected(self):
        for partial in ([False],[self.data[0]['time']]*2,[1]):
            with self.assertRaises(ValueError):validate_policy(self.data,dict(self.policy,partial_times=partial))

    def test_strict_campaign_still_rejects_gaps(self):
        with self.assertRaises(ValueError):self.store.create('Strict',self.source,'BTC','Synthetic',items=[self.item])
