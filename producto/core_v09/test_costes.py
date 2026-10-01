"""El escenario base conserva la simulación, los costes adversos se registran."""
import unittest

from app import Simulation, demo_candles
from probar_costes import summarize


class CostsTests(unittest.TestCase):
    def test_base_matches_default_and_adverse_fill(self):
        candles = demo_candles(300)
        normal = Simulation(candles, "base")
        explicit = Simulation(candles, "base", fee_rate=.001, slippage_rate=0)
        self.assertEqual(normal.run_all()["equity"], explicit.run_all()["equity"])
        with_slip = Simulation(candles, "adverso", slippage_rate=.001)
        with_slip.run_all()
        if normal.trades:
            self.assertGreater(with_slip.trades[0]["price"], normal.trades[0]["price"])
        with self.assertRaises(ValueError):
            Simulation(candles, "bad", slippage_rate=-.1)

    def test_summary_counts_positive_windows(self):
        scenario = "base"
        row = {"escenario": scenario, "resultado_usdt": 10, "caida_maxima_pct": -2}
        rows = [row, {**row, "resultado_usdt": -4, "caida_maxima_pct": -5}]
        # Completar los demás escenarios con la misma muestra para probar el resumen.
        rows += [{**r, "escenario": name} for name in ("deslizamiento_005", "coste_elevado") for r in rows[:2]]
        summary = summarize(rows)
        self.assertEqual(summary[0]["ventanas_positivas"], 1)
        self.assertEqual(summary[0]["media_resultado_usdt"], 3)
        self.assertEqual(summary[0]["peor_caida_pct"], -5)


if __name__ == "__main__":
    unittest.main()
