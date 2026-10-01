import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from experiment_queue import ExperimentQueue
from strategy_catalog_v020 import Catalog
from robustness import Robustness
from research_lab import SOURCE,STRATEGIES
from research_desk import ResearchDesk
from news_context import NewsContext,parse

class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);p=Path(self.tmp.name)
        src=p/'bars.json';src.write_text(json.dumps(json.loads(SOURCE.read_text())[:800]))
        self.q=ExperimentQueue(p/'q.db',src);self.c=Catalog(p/'c.db');self.r=Robustness(self.q,self.c);self.d=ResearchDesk(p/'d.db',self.q,self.r,self.c)
        self.proposal=dict(title='Prueba controlada',summary='Reglas concretas de la plantilla revisadas.',url='https://example.com/test',market='crypto',symbol='BTCUSDT',template=next(iter(STRATEGIES)),kind='strategy',reviewed=True)
    def item(self):return self.d.snapshot()['proposals'][0]
    def submit(self,**fields):self.d.submit({**self.proposal,**fields});self.d.process_one();return self.item()
    def test_pipeline_and_dedupe(self):
        item=self.submit();self.assertEqual(item['state'],'PAPER_QUEUED');self.assertEqual(len(self.q.snapshot()['jobs']),1)
        self.q.run_one();self.d.process_one();item=self.item();self.assertIn(item['state'],('REJECTED','COMMITTEE_REVIEW'));self.assertEqual(len(item['committee']['votes']),3)
        self.assertEqual(self.d.submit(self.proposal)['state'],item['state']);self.assertEqual(len(self.d.snapshot()['proposals']),1);self.assertFalse(item['live_enabled'])
    def test_unreviewed_not_simulated(self):self.assertEqual(self.submit(reviewed=False)['state'],'NEEDS_REVIEW');self.assertEqual(self.q.snapshot()['jobs'],[])
    def test_other_markets_need_data(self):
        for market in ('stocks','indices_futures'):self.assertEqual(self.submit(market=market)['state'],'NEEDS_DATA')
    def test_new_rules_need_implementation(self):self.assertEqual(self.submit(template='novel')['state'],'NEEDS_IMPLEMENTATION')
    def test_pause_preserved(self):
        self.d.set_auto(False);self.submit();self.assertFalse(self.q.snapshot()['running']);self.q.run_one();self.assertEqual(self.q.snapshot()['jobs'][0]['state'],'QUEUED')
    def test_review_cannot_skip_filter(self):
        item=self.submit()
        with self.assertRaises(ValueError):self.d.review(item['id'],'approve_research','Una revisión humana')
    def test_review_only_creates_blocked_dossier(self):
        item=self.submit();item['state']='COMMITTEE_REVIEW';self.d._save(item)
        result=self.d.review(item['id'],'approve_research','Revisado para expediente');self.assertEqual(result,{'state':'REAL_AREA_BLOCKED','live_enabled':False})
        with self.assertRaises(ValueError):self.d.review(item['id'],'approve_research','Repetición bloqueada')
    def test_invalid_urls_and_flag(self):
        for url in ('javascript:alert(1)','https://user:pass@example.com','file:///tmp/xx'):
            with self.assertRaises(ValueError):self.d.submit({**self.proposal,'url':url})
        with self.assertRaises(ValueError):self.d.set_auto('true')
    def test_cancel_is_terminal(self):
        self.submit();self.q.control('cancel');self.d.process_one();self.assertEqual(self.item()['state'],'PAPER_STOPPED')
    def test_news_dates_and_script_url(self):
        raw=b'<rss><channel><item><title>Gains fall</title><link>https://example.com/a</link><pubDate>invalid</pubDate></item><item><title>X</title><link>javascript:alert(1)</link></item></channel></rss>'
        rows=parse(raw,'CoinDesk');self.assertEqual(len(rows),1);self.assertIsNone(rows[0]['published']);self.assertEqual(rows[0]['tone'],'mixed')
    def test_news_failures_reported(self):
        news=NewsContext(Path(self.tmp.name)/'n.db')
        with patch('news_context.urlopen',side_effect=OSError('offline')):news.refresh()
        state=news.snapshot();self.assertEqual(len(state['sources']),3);self.assertTrue(all(not s['ok'] for s in state['sources'].values()));self.assertEqual(state['headlines'],[])
