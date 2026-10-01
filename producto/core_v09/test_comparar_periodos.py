"""Comprueba separación temporal, capital independiente y salida local."""
import csv
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from app import demo_candles
from comparar_periodos import EXTRA_DAYS, WINDOW_DAYS, WINDOWS, get_candles, run_comparison, save_results


class CompareTests(unittest.TestCase):
    def test_independent_windows_and_saved_report(self):
        candles = demo_candles((WINDOWS * WINDOW_DAYS + EXTRA_DAYS) * 24)
        rows, trades = run_comparison(candles)
        self.assertEqual(len(rows), 3)
        self.assertEqual([r["periodo"] for r in rows], [1, 2, 3])
        self.assertTrue(all(r["patrimonio_usdt"] == round(10000 + r["resultado_usdt"], 2) for r in rows))
        self.assertTrue(all(t["periodo"] in (1, 2, 3) for t in trades))
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            report = save_results(rows, trades, output)
            self.assertTrue(report.is_file())
            with (output / "comparacion_periodos.csv").open(encoding="utf-8-sig", newline="") as f:
                self.assertEqual(len(list(csv.DictReader(f))), 3)

    def test_download_once_and_reuse_cache(self):
        candles = demo_candles((WINDOWS * WINDOW_DAYS + EXTRA_DAYS) * 24)
        end_ms = int(datetime(2026, 8, 30, tzinfo=timezone.utc).timestamp() * 1000)
        delta = end_ms - len(candles) * 3_600_000 - candles[0]["time"]
        for candle in candles:
            candle["time"] += delta
        calls = []
        def fetch(**kwargs):
            calls.append(kwargs)
            return candles
        with tempfile.TemporaryDirectory() as temp:
            self.assertEqual(get_candles("2026-08-30", Path(temp), fetch=fetch), candles)
            self.assertEqual(get_candles("2026-08-30", Path(temp), fetch=fetch), candles)
            self.assertEqual(len(calls), 1)


if __name__ == "__main__":
    unittest.main()
