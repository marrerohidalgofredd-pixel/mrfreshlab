import unittest

from decision_council import CouncilConfig
from office_state import DEPARTMENTS, OfficeStateCache, build_office_snapshot


class OfficeStateTests(unittest.TestCase):
    def setUp(self):
        self.cfg = CouncilConfig(min_quorum=3, long_threshold=0.2, short_threshold=-0.2)

    def test_keeps_all_ten_desks_visible_without_faking_votes(self):
        reports = {"tecnico": {"signal": "LONG", "confidence": 0.9}}
        state = build_office_snapshot(reports, config=self.cfg)
        self.assertEqual(len(state["departments"]), 10)
        self.assertEqual(state["council"]["quorum"], 1)
        missing = [d for d in state["departments"] if not d["has_report"]]
        self.assertEqual(len(missing), 9)
        self.assertTrue(all(d["status"] == "pending" for d in missing))

    def test_department_order_matches_v08_office(self):
        expected = [k for k, _ in DEPARTMENTS]
        state = build_office_snapshot({}, config=self.cfg)
        self.assertEqual([d["key"] for d in state["departments"]], expected)

    def test_risk_veto_blocks_trade_intent(self):
        reports = {
            "tecnico": {"signal": "LONG", "confidence": 0.9},
            "macro": {"signal": "LONG", "confidence": 0.8},
            "patrones": {"signal": "LONG", "confidence": 0.7},
            "riesgo": {"signal": "HOLD", "confidence": 0.9, "risk_veto": True},
        }
        state = build_office_snapshot(reports, config=self.cfg)
        self.assertEqual(state["phase"], "BLOCKED_BY_RISK")
        self.assertFalse(state["risk_gate"]["execution_allowed"])
        self.assertEqual(state["trade_intent"]["action"], "NO_TRADE")

    def test_valid_consensus_creates_paper_trade_intent_only(self):
        reports = {
            "tecnico": {"signal": "LONG", "confidence": 0.9},
            "macro": {"signal": "LONG", "confidence": 0.8},
            "patrones": {"signal": "LONG", "confidence": 0.7},
            "riesgo": {"signal": "HOLD", "confidence": 0.9, "allow_trade": True, "max_risk_pct": 0.5},
        }
        state = build_office_snapshot(reports, config=self.cfg)
        self.assertEqual(state["phase"], "DECISION_READY")
        self.assertEqual(state["trade_intent"]["action"], "LONG")
        self.assertEqual(state["trade_intent"]["execution_router"], "PAPER_ONLY")
        self.assertFalse(state["trade_intent"]["live_order"])

    def test_cache_does_not_recalculate_unchanged_reports(self):
        reports = {
            "tecnico": {"signal": "LONG", "confidence": 0.9},
            "macro": {"signal": "LONG", "confidence": 0.8},
            "patrones": {"signal": "HOLD", "confidence": 0.7},
        }
        cache = OfficeStateCache()
        first = cache.build(reports, config=self.cfg)
        second = cache.build(reports, config=self.cfg)
        self.assertTrue(first["recalculated"])
        self.assertFalse(second["recalculated"])
        self.assertEqual(first["council"]["input_hash"], second["council"]["input_hash"])

    def test_pending_and_errors_appear_in_timeline(self):
        reports = {
            "macro": {"status": "pending"},
            "patrones": {"status": "error"},
        }
        state = build_office_snapshot(reports, config=self.cfg)
        text = " ".join(e["message"] for e in state["timeline"])
        self.assertIn("esperando datos", text)
        self.assertIn("error de informe", text)


if __name__ == "__main__":
    unittest.main()
