import hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import unittest
from campaigns import Campaigns
from incubator import MARKETS
from incubator_registry import IncubatorRegistry


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.file = root / 'evidence.json'
        self.file.write_text('{}')
        self.files = [{'path': str(self.file), 'sha256': hashlib.sha256(self.file.read_bytes()).hexdigest()}]
        self.ledger = Campaigns(root / 'campaigns.db')
        self.registry = IncubatorRegistry(self.ledger)
        self.evidence = dict(instrument=MARKETS['btc'], start='2021-09-01T00:00:00Z',
                             end_exclusive='2026-09-01T00:00:00Z', dataset_sha256='a'*64)

    def register(self, request='one', **kwargs):
        return self.registry.register('btc-study', 'btc', self.evidence, self.files, request, **kwargs)

    def test_restart_and_retry_preserve_exactly_one_revision(self):
        first = self.register()
        self.registry = IncubatorRegistry(Campaigns(self.ledger.path))
        self.assertEqual(self.register(), first)
        self.assertEqual(len(self.registry.history('btc-study')), 1)
        self.assertFalse(first['runnable'])
        with self.ledger.connection() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM campaigns').fetchone()[0], 0)

    def test_conflicting_request_does_not_overwrite(self):
        self.register()
        self.evidence['costs_verified'] = True
        with self.assertRaises(ValueError): self.register()
        self.assertEqual(len(self.registry.history('btc-study')), 1)

    def test_update_appends_and_retains_previous_blockers(self):
        first = self.register()
        self.evidence['calendar_verified'] = True
        second = self.register('two', expected_revision=1)
        self.assertEqual(second['previous_sha256'], first['payload_sha256'])
        history = self.registry.history('btc-study')
        self.assertIn('CALENDAR', history[0]['assessment']['blockers'])
        self.assertNotIn('CALENDAR', history[1]['assessment']['blockers'])
        with self.assertRaises(ValueError): self.register('stale', expected_revision=1)

    def test_changed_artifact_fails_without_record(self):
        self.file.write_text('changed')
        with self.assertRaises(ValueError): self.register()
        self.assertEqual(self.registry.history('btc-study'), [])

    def test_concurrent_retries_make_one_record(self):
        with ThreadPoolExecutor(max_workers=6) as pool:
            records = list(pool.map(lambda _: self.register(), range(12)))
        self.assertTrue(all(r == records[0] for r in records))
        self.assertEqual(len(self.registry.history('btc-study')), 1)

    def test_corruption_is_rejected(self):
        self.register()
        with self.ledger.connection() as db:
            db.execute("UPDATE incubator_revisions SET payload='{}'")
        with self.assertRaises(ValueError): self.registry.status()

    def test_all_declared_gates_cannot_create_runnable_strategy(self):
        for key in ('integrity_verified', 'calendar_verified', 'costs_verified', 'product_model_verified', 'final_independent'):
            self.evidence[key] = True
        r = self.register()
        self.assertFalse(r['runnable'])
        self.assertIsNone(r['campaign_id'])
        self.assertFalse(r['assessment']['paper_review_eligible'])
