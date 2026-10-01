"""Paginación horaria, huecos y equivalencia de la reproducción acelerada."""
import copy
import unittest
from datetime import datetime, timezone

from analytics import update_outcomes
from app import Simulation, demo_candles
from history import DAY_MS, HOUR_MS, fetch_history


class BacktestTests(unittest.TestCase):
    def test_pages_cover_exact_interval_without_repeats(self):
        current = 200_000 * HOUR_MS + 20_000
        requests = []
        def page(start, end):
            requests.append((start, end))
            return [[t, "100", "102", "99", "101", "10", t + HOUR_MS - 1]
                    for t in range(start, min(end + 1, start + 1000*HOUR_MS), HOUR_MS)]
        candles = fetch_history(45, 30, fetch_page=page, now_ms=current)
        self.assertEqual(len(candles), 45*24)
        self.assertEqual(len(requests), 2)
        expected_start = current // HOUR_MS * HOUR_MS - 75*DAY_MS
        self.assertEqual(candles[0]["time"], expected_start)
        self.assertEqual(candles[-1]["time"], expected_start + (45*24-1)*HOUR_MS)

    def test_missing_candle_fails_instead_of_silent_backtest(self):
        current = 200_000 * HOUR_MS + 20_000
        def gap(start, end):
            return [[start+HOUR_MS, "100", "101", "99", "100", "10", start+2*HOUR_MS-1]]
        with self.assertRaisesRegex(RuntimeError, "hueco"):
            fetch_history(7, 30, fetch_page=gap, now_ms=current)

    def test_fixed_end_date_reproduces_exact_utc_window(self):
        def page(start, end):
            return [[t, "100", "102", "99", "101", "10", t + HOUR_MS - 1]
                    for t in range(start, min(end + 1, start + 1000*HOUR_MS), HOUR_MS)]
        now = int(datetime(2026, 9, 28, tzinfo=timezone.utc).timestamp() * 1000)
        candles = fetch_history(7, end_date="2026-08-30", fetch_page=page, now_ms=now)
        expected = int(datetime(2026, 8, 23, tzinfo=timezone.utc).timestamp() * 1000)
        self.assertEqual(candles[0]["time"], expected)
        self.assertEqual(candles[-1]["time"], expected + 167*HOUR_MS)

    def test_fast_and_manual_replay_match(self):
        candles = demo_candles(190)
        fast = Simulation(candles, "TEST")
        manual = Simulation(candles, "TEST")
        fast_final = fast.run_all()
        for _ in range(manual.state()["total"]):
            manual.step()
        self.assertEqual(fast_final["trades"], manual.state()["trades"])
        self.assertEqual(fast_final["equity"], manual.state()["equity"])
        old_style = copy.deepcopy(fast.decisions)
        update_outcomes(old_style, candles)
        self.assertEqual([d.get("outcomes") for d in fast.decisions],
                         [d.get("outcomes") for d in old_style])


if __name__ == "__main__":
    unittest.main()
