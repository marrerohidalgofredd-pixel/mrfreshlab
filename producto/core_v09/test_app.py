"""Pruebas del comportamiento de ejecución y límites con datos controlados."""
import unittest
from unittest.mock import patch

from app import INITIAL_CASH, Simulation, WARMUP


def bars(next_open=100, next_low=99, next_close=101):
    candles = []
    for i in range(WARMUP + 3):
        opening = next_open if i == WARMUP else 100
        closing = next_close if i == WARMUP else 100
        low = next_low if i == WARMUP else 99
        candles.append({"time": 1_700_000_000_000 + i * 3_600_000,
                        "open": opening, "high": max(opening, closing) + 1,
                        "low": low, "close": closing, "volume": 100})
    return candles


def votes(history):
    return [{"name": n, "vote": 1, "reason": "prueba"}
            for n in ("Técnico", "Tendencia", "Volumen")]


class TradingFloorTests(unittest.TestCase):
    def test_next_open_and_capped_exposure(self):
        sim = Simulation(bars(next_open=105, next_low=104, next_close=106), "TEST")
        with patch("app.opinions", side_effect=votes) as fn:
            state = sim.step()
        self.assertEqual(fn.call_args.args[0][-1]["time"], sim.candles[WARMUP-1]["time"])
        self.assertEqual(state["trades"][0]["price"], 105)
        self.assertEqual(state["latest"]["signal_time"], sim.candles[WARMUP-1]["time"])
        self.assertLessEqual(state["trades"][0]["btc"] * 105, INITIAL_CASH * .15 + .001)

    def test_intrabar_stop_and_fees(self):
        sim = Simulation(bars(next_open=100, next_low=97, next_close=102), "TEST")
        with patch("app.opinions", side_effect=votes):
            state = sim.step()
        self.assertEqual([t["side"] for t in state["trades"]], ["COMPRA", "VENTA"])
        self.assertEqual(state["trades"][-1]["price"], 98)
        self.assertEqual(state["btc"], 0)
        self.assertLess(state["equity"], INITIAL_CASH)

    def test_gap_below_stop_fills_at_open(self):
        sim = Simulation(bars(next_open=100, next_low=99, next_close=100), "TEST")
        with patch("app.opinions", side_effect=votes):
            sim.step()
        sim.candles[WARMUP+1].update(open=95, high=96, low=94, close=95)
        with patch("app.opinions", side_effect=votes):
            state = sim.step()
        self.assertEqual(state["trades"][-1]["side"], "VENTA")
        self.assertEqual(state["trades"][-1]["price"], 95)

    def test_no_live_order_interface(self):
        sim = Simulation(bars(), "TEST")
        self.assertEqual(sim.state()["equity"], INITIAL_CASH)
        self.assertEqual(sim.state()["trades"], [])


if __name__ == "__main__":
    unittest.main()
