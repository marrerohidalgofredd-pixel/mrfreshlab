"""Comprueba señales nuevas, precio de cruce, persistencia y stops en seguimiento."""
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from app import Simulation, WARMUP
from live import LiveSimulation


def history(last_time):
    return [{"time": last_time - (99-i)*3_600_000,
             "open": 100.0, "high": 101.0, "low": 99.0,
             "close": 100.0, "volume": 100.0} for i in range(100)]


def positive(_):
    return [{"name": n, "vote": 1, "reason": "prueba"}
            for n in ("Técnico", "Tendencia", "Volumen")]


class LiveTests(unittest.TestCase):
    def test_new_candle_only_once_stop_and_restart(self):
        with tempfile.TemporaryDirectory() as folder:
            last = int(time.time() // 3600) * 3_600_000 - 2 * 3_600_000
            clock = (last + 2 * 3_600_000 + 30_000) / 1000
            market = {"history": history(last), "price": 100.0}
            def fetch():
                return market["history"], market["price"], int(clock*1000)
            db = Path(folder) / "live.sqlite3"
            with patch("live.time.time", return_value=clock):
                sim = LiveSimulation(db, fetch)
            self.assertEqual(sim.state()["trades"], [])  # no retrospectiva inicial
            market["history"] = history(last+3_600_000)
            market["price"] = 101.0
            with patch("live.time.time", return_value=clock), patch("live.opinions", side_effect=positive):
                after_buy = sim.poll_once()
            self.assertEqual(len(after_buy["trades"]), 1)
            self.assertEqual(after_buy["trades"][0]["price"], 101.0)
            self.assertEqual(after_buy["latest"]["signal_time"], last+3_600_000)
            with patch("live.time.time", return_value=clock), patch("live.opinions", side_effect=positive):
                sim.poll_once()
            self.assertEqual(len(sim.trades), 1)  # no doble ejecución
            with patch("live.time.time", return_value=clock):
                restored = LiveSimulation(db, fetch)
            self.assertEqual(restored.btc, sim.btc)
            self.assertEqual(len(restored.trades), 1)
            market["price"] = 97.0
            with patch("live.time.time", return_value=clock):
                stopped = restored.poll_once()
            self.assertEqual([t["side"] for t in stopped["trades"]], ["COMPRA", "VENTA"])
            self.assertEqual(stopped["trades"][-1]["price"], 97.0)
            self.assertLess(stopped["max_drawdown_pct"], 0)

    def test_pausing_prevents_buy_and_replay_max_drawdown(self):
        with tempfile.TemporaryDirectory() as folder:
            last = int(time.time() // 3600) * 3_600_000 - 2 * 3_600_000
            clock = (last + 2 * 3_600_000 + 30_000) / 1000
            market = {"history": history(last), "price": 100.0}
            def fetch():
                return market["history"], market["price"], int(clock*1000)
            with patch("live.time.time", return_value=clock):
                sim = LiveSimulation(Path(folder)/"live.sqlite3", fetch)
            sim.toggle_pause()
            market["history"] = history(last+3_600_000)
            with patch("live.time.time", return_value=clock), patch("live.opinions", side_effect=positive):
                state = sim.poll_once()
            self.assertTrue(state["paused"])
            self.assertEqual(state["trades"], [])
            replay = Simulation(history(last), "TEST")
            with patch("app.opinions", side_effect=positive):
                replay.candles[WARMUP].update(open=100,low=96,close=100)
                replay.step()
            self.assertLess(replay.state()["max_drawdown_pct"], 0)
            self.assertEqual(replay.state()["drawdown_pct"], replay.state()["max_drawdown_pct"])


if __name__ == "__main__":
    unittest.main()
