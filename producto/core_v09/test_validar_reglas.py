"""La selección depende solo de las dos primeras ventanas."""
import unittest

from app import Simulation, demo_candles
from validar_reglas import evaluate, select_rule


class ValidationTests(unittest.TestCase):
    def test_default_rule_is_unchanged_and_stricter_rule_changes_signals(self):
        candles = demo_candles(300)
        self.assertEqual(Simulation(candles, "A").run_all()["trades"],
                         Simulation(candles, "B", consensus=2).run_all()["trades"])
        with self.assertRaises(ValueError):
            Simulation(candles, "C", consensus=4)

    def test_selection_without_holdout(self):
        rows = [{"votos_necesarios": threshold, "resultado_usdt": pnl,
                 "operaciones_cerradas": n}
                for threshold, values in ((2, ((-20, 7), (-10, 7))),
                                          (3, ((5, 6), (8, 6))))
                for pnl, n in values]
        self.assertEqual(select_rule(rows)[0], 3)
        rows[2]["operaciones_cerradas"] = 0
        rows[3]["operaciones_cerradas"] = 0
        self.assertEqual(select_rule(rows)[0], 2)


if __name__ == "__main__":
    unittest.main()
