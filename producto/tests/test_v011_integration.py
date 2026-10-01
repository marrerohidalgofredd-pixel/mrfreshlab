import tempfile
import unittest
from pathlib import Path

from integration_v010_to_v011 import MrfreshV011
from memory_network import MemoryPolicy


class V011IntegrationTests(unittest.TestCase):
    def test_state_contains_decision_and_collective_memory(self):
        with tempfile.TemporaryDirectory() as td:
            app = MrfreshV011(Path(td) / "memory.db", memory_policy=MemoryPolicy(meeting_quorum=2, accept_ratio=1.0))
            reports = {
                "seleccion": {
                    "signal": "LONG", "confidence": 0.8,
                    "missing_data": [{"key": "asset.sector", "description": "sector"}],
                },
                "macro": {
                    "signal": "HOLD", "confidence": 0.7,
                    "memory_findings": [{"key": "asset.sector", "value": "Tecnologia", "source": "demo", "confidence": 0.9}],
                },
                "riesgo": {
                    "signal": "HOLD", "confidence": 0.9, "allow_trade": True,
                    "memory_reviews": [{"key": "asset.sector", "vote": "ACCEPT", "confidence": 0.9}],
                },
                "tecnico": {
                    "signal": "LONG", "confidence": 0.9,
                    "memory_reviews": [{"key": "asset.sector", "vote": "ACCEPT", "confidence": 0.9}],
                },
                "cartera": {"signal": "LONG", "confidence": 0.7},
                "patrones": {"signal": "LONG", "confidence": 0.7},
            }
            state = app.build_state(reports)
            self.assertEqual(state["version"], "0.11")
            self.assertEqual(state["mode"], "PAPER_ONLY")
            self.assertFalse(state["architecture"]["live_orders_enabled"])
            self.assertEqual(state["memory_network"]["counts"]["shared_facts"], 1)
            self.assertEqual(state["memory_network"]["counts"]["open_gaps"], 0)
            self.assertIn("council", state)
            self.assertIn("risk_gate", state)

    def test_gap_is_broadcast_to_all_agents(self):
        with tempfile.TemporaryDirectory() as td:
            app = MrfreshV011(Path(td) / "memory.db")
            state = app.build_state({
                "dcf": {"status": "pending", "missing_data": [{"key": "fundamentals.wacc"}]}
            })
            self.assertEqual(state["memory_network"]["counts"]["open_gaps"], 1)
            self.assertTrue(all(a["open_gaps_known"] == 1 for a in state["memory_network"]["agents"]))


if __name__ == "__main__":
    unittest.main()
