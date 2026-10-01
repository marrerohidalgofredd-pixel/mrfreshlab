"""Comprueba maduración temporal de señales y bloqueo de señales caducadas."""
import tempfile
import time
import json
from contextlib import closing
import sqlite3
import unittest
from pathlib import Path
from unittest.mock import patch

from analytics import agent_stats, trade_stats, update_outcomes
from live import LiveSimulation
from test_live import history, positive


class AnalyticsTests(unittest.TestCase):
    def test_old_live_state_restores_with_new_risk_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "old.sqlite3"
            old = {"session": "old", "cash": 8500.0, "btc": 15.0, "stop": 98.0,
                   "entry": 100.0, "day": None, "day_start": 10000.0,
                   "blocked": False, "paused": True, "last_seen": None,
                   "last_price": 100.0, "last_checked": None, "trades": [],
                   "decisions": [], "equity_points": [], "peak_equity": 10000.0,
                   "max_drawdown_pct": 0.0}
            with closing(sqlite3.connect(db)) as conn, conn:
                conn.execute("CREATE TABLE live_state (id INTEGER PRIMARY KEY, payload TEXT NOT NULL)")
                conn.execute("INSERT INTO live_state VALUES(1,?)", (json.dumps(old),))
            sim = LiveSimulation(db, lambda: (history(1_700_000_000_000), 100., int(time.time()*1000)))
            self.assertEqual(sim.state()["equity"], 10000)
            self.assertTrue(sim.paused)
            self.assertEqual(sim.last_equity, 10000)

    def test_future_candles_never_score_early(self):
        bars = history(1_700_000_000_000)
        decision = {"signal_time": bars[-1]["time"], "agents": positive(None)}
        update_outcomes([decision], bars)
        self.assertEqual(decision["outcomes"], {})
        for i in range(1, 6):
            bars.append({**bars[-1], "time": bars[-1]["time"] + 3_600_000,
                         "close": 100 + i})
            update_outcomes([decision], bars)
            self.assertEqual(set(decision["outcomes"]), {str(h) for h in (1, 3, 5) if h <= i})
        self.assertEqual(agent_stats([decision])["Técnico"]["3"]["correct"], 1)

    def test_stale_signal_does_not_buy(self):
        with tempfile.TemporaryDirectory() as folder:
            now = int(time.time() * 1000)
            old = (now // 3_600_000 - 5) * 3_600_000
            market = {"bars": history(old)}
            def fetch():
                return market["bars"], 101.0, int(time.time() * 1000)
            sim = LiveSimulation(Path(folder) / "state.sqlite3", fetch)
            market["bars"] = history(old + 3_600_000)
            with patch("live.opinions", side_effect=positive):
                state = sim.poll_once()
            self.assertTrue(state["latest"]["stale"])
            self.assertEqual(state["trades"], [])

    def test_round_trip_counts_fees(self):
        trades = [{"side": "COMPRA", "btc": 1, "price": 100, "fee_usdt": .1},
                  {"side": "VENTA", "btc": 1, "price": 110, "fee_usdt": .11}]
        stats = trade_stats(trades, 10009.79, 10009.79)
        self.assertEqual(stats["expectancy_usdt"], 9.79)
        self.assertEqual(stats["fees_usdt"], .21)
        self.assertEqual(stats["win_rate_pct"], 100)


if __name__ == "__main__":
    unittest.main()

