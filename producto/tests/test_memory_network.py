import tempfile
import unittest
from pathlib import Path

from memory_network import AGENTS, MemoryNetwork, MemoryPolicy


class MemoryNetworkTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "memory.db"
        self.net = MemoryNetwork(self.db, policy=MemoryPolicy(meeting_quorum=3, accept_ratio=2/3, min_candidate_confidence=0.5))

    def tearDown(self):
        self.tmp.cleanup()

    def test_gap_is_shared_and_deduplicated(self):
        a = self.net.declare_gap("dcf", "fundamentals.wacc")
        b = self.net.declare_gap("riesgo", "fundamentals.wacc")
        self.assertEqual(a["gap_id"], b["gap_id"])
        snap = self.net.snapshot()
        self.assertEqual(snap["counts"]["open_gaps"], 1)
        self.assertEqual(snap["gaps"][0]["watchers"], len(AGENTS))

    def test_discovery_opens_meeting(self):
        self.net.declare_gap("seleccion", "asset.sector")
        p = self.net.propose_discovery("macro", "asset.sector", "Tecnologia", source="dataset", confidence=0.9)
        self.assertEqual(p["status"], "MEETING_OPEN")
        self.assertEqual(self.net.snapshot()["counts"]["active_meetings"], 1)

    def test_quorum_accepts_and_propagates_to_all_agents(self):
        self.net.declare_gap("seleccion", "asset.sector")
        p = self.net.propose_discovery("macro", "asset.sector", "Tecnologia", source="dataset", confidence=0.9)
        for agent in ["dcf", "riesgo", "tecnico"]:
            result = self.net.submit_review(agent, meeting_id=p["meeting_id"], vote="ACCEPT", confidence=0.9)
        self.assertEqual(result["status"], "ACCEPTED")
        snap = self.net.snapshot()
        self.assertEqual(snap["counts"]["shared_facts"], 1)
        self.assertEqual(snap["counts"]["resolved_gaps"], 1)
        for agent, _ in AGENTS:
            m = self.net.get(agent, "asset.sector")
            self.assertIsNotNone(m)
            self.assertEqual(m["value"], "Tecnologia")
            self.assertEqual(m["scope"], "SHARED")

    def test_presenter_cannot_validate_own_candidate(self):
        self.net.declare_gap("seleccion", "asset.sector")
        p = self.net.propose_discovery("macro", "asset.sector", "Tecnologia", source="dataset", confidence=0.9)
        r = self.net.submit_review("macro", meeting_id=p["meeting_id"], vote="ACCEPT")
        self.assertEqual(r["status"], "PRESENTER_CANNOT_REVIEW")

    def test_rejected_candidate_reopens_gap(self):
        self.net.declare_gap("dcf", "fundamentals.wacc")
        p = self.net.propose_discovery("tecnico", "fundamentals.wacc", 0.08, source="bad_source", confidence=0.8)
        self.net.submit_review("dcf", meeting_id=p["meeting_id"], vote="REJECT")
        self.net.submit_review("riesgo", meeting_id=p["meeting_id"], vote="REJECT")
        r = self.net.submit_review("macro", meeting_id=p["meeting_id"], vote="ACCEPT")
        self.assertEqual(r["status"], "REJECTED")
        self.assertEqual(self.net.snapshot()["gaps"][0]["status"], "OPEN")

    def test_low_confidence_stays_private(self):
        self.net.declare_gap("dcf", "fundamentals.wacc")
        r = self.net.propose_discovery("tecnico", "fundamentals.wacc", 0.08, source="weak", confidence=0.2)
        self.assertEqual(r["status"], "LOW_CONFIDENCE")
        self.assertEqual(self.net.snapshot()["counts"]["active_meetings"], 0)
        self.assertEqual(self.net.get("tecnico", "fundamentals.wacc")["scope"], "PRIVATE")

    def test_conflict_never_overwrites_existing_shared_fact(self):
        self.net.declare_gap("seleccion", "asset.sector")
        p1 = self.net.propose_discovery("macro", "asset.sector", "Tecnologia", source="source1", confidence=0.9)
        for a in ["dcf", "riesgo", "tecnico"]:
            self.net.submit_review(a, meeting_id=p1["meeting_id"], vote="ACCEPT", confidence=0.9)

        # Open a new gap manually by asking for a correction/verification under the same key.
        with self.net._db() as conn:
            gap_id = "gap_manual_conflict"
            conn.execute(
                "INSERT INTO gaps(gap_id,fact_key,description,priority,status,created_by,created_at) VALUES(?,?,?,'high','OPEN',?,datetime('now'))",
                (gap_id, "asset.sector", "verificacion", "dcf"),
            )
        p2 = self.net.propose_discovery("competencia", "asset.sector", "Energia", source="source2", confidence=0.95)
        for a in ["dcf", "riesgo", "tecnico"]:
            r = self.net.submit_review(a, meeting_id=p2["meeting_id"], vote="ACCEPT", confidence=0.9)
        self.assertEqual(r["status"], "CONFLICT")
        self.assertEqual(self.net.get("macro", "asset.sector")["value"], "Tecnologia")

    def test_ingest_reports_can_close_gap_in_one_cycle(self):
        reports = {
            "dcf": {"missing_data": [{"key": "fundamentals.wacc", "description": "WACC"}]},
            "macro": {"memory_findings": [{"key": "fundamentals.wacc", "value": 0.08, "source": "demo", "confidence": 0.9}]},
            "riesgo": {"memory_reviews": [{"key": "fundamentals.wacc", "vote": "ACCEPT", "confidence": 0.9}]},
            "tecnico": {"memory_reviews": [{"key": "fundamentals.wacc", "vote": "ACCEPT", "confidence": 0.9}]},
            "resultados": {"memory_reviews": [{"key": "fundamentals.wacc", "vote": "ACCEPT", "confidence": 0.9}]},
        }
        snap = self.net.ingest_reports(reports)
        self.assertEqual(snap["counts"]["shared_facts"], 1)
        self.assertEqual(snap["counts"]["open_gaps"], 0)

    def test_persists_across_network_restarts(self):
        self.net.declare_gap("seleccion", "asset.country")
        p = self.net.propose_discovery("macro", "asset.country", "ES", source="dataset", confidence=0.9)
        for a in ["dcf", "riesgo", "tecnico"]:
            self.net.submit_review(a, meeting_id=p["meeting_id"], vote="ACCEPT")
        reloaded = MemoryNetwork(self.db, policy=self.net.policy)
        self.assertEqual(reloaded.get("cartera", "asset.country")["value"], "ES")


if __name__ == "__main__":
    unittest.main()
