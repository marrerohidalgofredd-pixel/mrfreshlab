import unittest
from decision_council import CouncilConfig, DecisionCache, decide


class DecisionCouncilTests(unittest.TestCase):
    def setUp(self):
        self.cfg = CouncilConfig(min_quorum=3, long_threshold=0.20, short_threshold=-0.20)

    def test_no_missing_data_is_invented(self):
        reports = {
            "tecnico": {"status": "ok", "signal": "LONG", "confidence": 0.8},
            "macro": {"status": "pending"},
            "patrones": {"status": "error"},
        }
        d = decide(reports, config=self.cfg)
        self.assertEqual(d.decision, "NO_TRADE")
        self.assertEqual(d.quorum, 1)
        self.assertIn("macro", d.pending_departments)
        self.assertIn("patrones", d.error_departments)

    def test_long_consensus(self):
        reports = {
            "tecnico": {"signal": "LONG", "confidence": 0.9},
            "macro": {"signal": "LONG", "confidence": 0.7},
            "patrones": {"signal": "HOLD", "confidence": 0.6},
        }
        d = decide(reports, config=self.cfg)
        self.assertEqual(d.decision, "LONG")
        self.assertGreater(d.consensus_score, 0.20)

    def test_short_consensus(self):
        reports = {
            "tecnico": {"signal": "SHORT", "confidence": 0.9},
            "macro": {"signal": "SHORT", "confidence": 0.7},
            "patrones": {"signal": "HOLD", "confidence": 0.6},
        }
        d = decide(reports, config=self.cfg)
        self.assertEqual(d.decision, "SHORT")

    def test_risk_veto_has_priority(self):
        reports = {
            "tecnico": {"signal": "LONG", "confidence": 1.0},
            "macro": {"signal": "LONG", "confidence": 1.0},
            "patrones": {"signal": "LONG", "confidence": 1.0},
            "riesgo": {"signal": "LONG", "confidence": 1.0, "risk_veto": True},
        }
        d = decide(reports, config=self.cfg)
        self.assertEqual(d.decision, "NO_TRADE")
        self.assertTrue(d.risk_veto)

    def test_uses_strictest_explicit_risk_cap(self):
        reports = {
            "tecnico": {"signal": "LONG", "confidence": 0.9, "max_risk_pct": 1.0},
            "macro": {"signal": "LONG", "confidence": 0.7},
            "riesgo": {"signal": "HOLD", "confidence": 0.8, "max_risk_pct": 0.5},
        }
        d = decide(reports, config=self.cfg)
        self.assertEqual(d.max_risk_pct, 0.5)

    def test_dedup_cache(self):
        reports = {
            "tecnico": {"signal": "LONG", "confidence": 0.9},
            "macro": {"signal": "LONG", "confidence": 0.7},
            "patrones": {"signal": "HOLD", "confidence": 0.6},
        }
        cache = DecisionCache()
        _, first = cache.decide_if_changed(reports, config=self.cfg)
        _, second = cache.decide_if_changed(reports, config=self.cfg)
        self.assertTrue(first)
        self.assertFalse(second)


if __name__ == "__main__":
    unittest.main()
