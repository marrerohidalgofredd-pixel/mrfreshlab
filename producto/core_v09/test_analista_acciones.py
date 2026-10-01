"""Comprueba validación y bloqueo de planes basados en velas antiguas."""
import unittest
from datetime import date, timedelta

from analista_acciones import metric, read_bars, render


def bars_csv(today, count=300):
    lines = ["Date,Open,High,Low,Close,Volume"]
    price = 100.0
    start = today - timedelta(days=count + 30)
    for i in range(count):
        d = start + timedelta(days=i)
        price += .1
        lines.append(f"{d},{price:.2f},{price+1:.2f},{price-1:.2f},{price:.2f},100000")
    return "\n".join(lines)


class StockTests(unittest.TestCase):
    def test_stale_plan_is_neutral_and_inputs_are_escaped(self):
        today = date(2026, 9, 28)
        data = read_bars(bars_csv(today), today=today)
        out = metric(data, today=today)
        self.assertTrue(out["stale"])
        self.assertFalse(out["actionable"])
        self.assertEqual(out["conviction"], "neutral")
        page = render("X<script>", "USD", "archivo", out)
        self.assertNotIn("<script>", page)
        self.assertIn("OBSERVACIÓN", page)

    def test_missing_and_repeated_days_rejected(self):
        today = date(2026, 9, 28)
        with self.assertRaisesRegex(ValueError, "260"):
            read_bars(bars_csv(today, 20), today=today)
        source = bars_csv(today)
        with self.assertRaisesRegex(ValueError, "duplicadas"):
            read_bars(source + "\n" + source.splitlines()[-1], today=today)


if __name__ == "__main__":
    unittest.main()
