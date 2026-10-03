import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from btc_capture import Capture
from btc_supervisor import instrument
from paper_readiness import assess, persist
from test_btc_supervisor import metadata


class ReadinessTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / 'input'

    def seed(self):
        self.root.mkdir()
        capture = Capture(self.root / 'observations.db')
        capture.ingest([[0, '10', '12', '8', '10', '2', 59999, '20', 1, '1', '10', '0']], 60001, 60001)
        value = instrument(metadata(), 60001)
        (self.root / 'instrument.json').write_text(json.dumps(value), encoding='utf-8')

    def test_missing_inputs_create_nothing_and_never_fetch(self):
        with patch('btc_capture.public_get', side_effect=AssertionError('No network')):
            result = assess(self.root, 60002)
        self.assertFalse(self.root.exists())
        self.assertIn('CURRENT_DATA', result['blockers'])
        self.assertIn('INSTRUMENT_METADATA', result['blockers'])

    def test_fresh_observations_do_not_grant_paper_or_real(self):
        self.seed()
        result = assess(self.root, 60002)
        self.assertTrue(result['data_ready'])
        self.assertFalse(result['paper_ready'])
        self.assertFalse(result['execution_eligible'])
        self.assertFalse(result['live_orders_enabled'])
        self.assertIn('COST_MODEL', result['blockers'])
        self.assertIn('EUR_QUOTE_CONVERSION', result['blockers'])

    def test_time_is_rechecked_even_when_files_unchanged(self):
        self.seed()
        self.assertTrue(assess(self.root, 60002)['data_ready'])
        self.assertIn('CURRENT_DATA', assess(self.root, 200000)['blockers'])
        self.assertIn('METADATA_FRESHNESS', assess(self.root, 90_000_000)['blockers'])
        self.assertIn('METADATA_FRESHNESS', assess(self.root, 60000)['blockers'])

    def test_invalid_metadata_and_corrupt_database_block(self):
        self.seed()
        (self.root / 'instrument.json').write_text('null')
        (self.root / 'observations.db').write_bytes(b'broken')
        result = assess(self.root, 60002)
        self.assertIn('CURRENT_DATA', result['blockers'])
        self.assertIn('INSTRUMENT_METADATA', result['blockers'])

    def test_manual_approval_fields_cannot_bypass_checks(self):
        self.seed()
        file = self.root / 'instrument.json'
        value = json.loads(file.read_text())
        value.update(fees=0, paper_ready=True, execution_eligible=True, strategy_approved=True)
        file.write_text(json.dumps(value))
        result = assess(self.root, 60002)
        self.assertFalse(result['paper_ready'])
        self.assertIn('STRATEGY_APPROVAL', result['blockers'])

    def test_notify_only_when_evidence_or_state_changes(self):
        self.seed()
        output = Path(self.tmp.name) / 'reports/status.json'
        self.assertTrue(persist(assess(self.root, 60002), output)['changed'])
        self.assertFalse(persist(assess(self.root, 60003), output)['changed'])
        self.assertTrue(persist(assess(self.root, 200000), output)['changed'])
        self.assertFalse(persist(assess(self.root, 200001), output)['changed'])
        self.assertEqual(json.loads(output.read_text())['observed_at'], 200001)
