"""Compara tres ventanas históricas independientes, sin enviar órdenes."""
from __future__ import annotations

import argparse
import csv
import html
import json
from datetime import date, datetime, timezone
from pathlib import Path

from app import FEE, INITIAL_CASH, MAX_EXPOSURE, Simulation, WARMUP
from history import DAY_MS, HOUR_MS, fetch_history

HERE = Path(__file__).resolve().parent
WINDOWS = 3
WINDOW_DAYS = 120
EXTRA_DAYS = 3  # 72 velas previas; cada ventana emplea exactamente 60 para calentar.


def validated_candles(candles, expected, end_date=None):
    if len(candles) != expected:
        raise RuntimeError("El histórico guardado no tiene la longitud esperada")
    if end_date is not None:
        end_day = date.fromisoformat(end_date)
        end_ms = int(datetime(end_day.year, end_day.month, end_day.day,
                              tzinfo=timezone.utc).timestamp() * 1000)
        if candles[0]["time"] != end_ms - expected * HOUR_MS or candles[-1]["time"] != end_ms - HOUR_MS:
            raise RuntimeError("El histórico guardado no corresponde a la fecha solicitada")
    for previous, current in zip(candles, candles[1:]):
        if (current["time"] - previous["time"] != HOUR_MS
                or current["low"] <= 0 or current["low"] > min(current["open"], current["close"])
                or current["high"] < max(current["open"], current["close"])):
            raise RuntimeError("El histórico guardado contiene huecos o precios inválidos")
    return candles


def get_candles(end_date, output, fetch=fetch_history):
    days = WINDOWS * WINDOW_DAYS + EXTRA_DAYS
    cache = output / f"velas_BTCUSDT_1h_{days}d_hasta_{end_date}.json"
    if cache.exists():
        print("Usando velas históricas ya descargadas para esta fecha.", flush=True)
        return validated_candles(json.loads(cache.read_text(encoding="utf-8")), days * 24, end_date)
    print(f"Descargando {days} días de velas cerradas de Binance; puede tardar unos minutos...", flush=True)
    candles = validated_candles(fetch(days=days, end_date=end_date), days * 24, end_date)
    output.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(candles, separators=(",", ":")), encoding="utf-8")
    return candles


def period_label(timestamp):
    return datetime.fromtimestamp(timestamp / 1000, timezone.utc).strftime("%d/%m/%Y")


def run_comparison(candles):
    """No se reajusta ninguna regla entre ventanas. Capital y límites se reinician."""
    rows = []
    trades = []
    start = EXTRA_DAYS * 24
    count = WINDOW_DAYS * 24
    for i in range(WINDOWS):
        first = start + i * count
        last = first + count
        sample = candles[first - WARMUP:last]
        if len(sample) != WARMUP + count:
            raise RuntimeError("Ventana histórica incompleta")
        sim = Simulation(sample, f"PERIODO {i + 1}")
        result = sim.run_all()
        stats = result["analytics"]
        first_open = sample[WARMUP]["open"]
        last_close = sample[-1]["close"]
        # Referencia: mantener un 15 % inicial en BTC con comisión de compra.
        budget = INITIAL_CASH * MAX_EXPOSURE
        units = budget / (first_open * (1 + FEE))
        hold_equity = INITIAL_CASH - budget + units * last_close
        row = {
            "periodo": i + 1, "inicio_utc": period_label(sample[WARMUP]["time"]),
            "fin_utc": period_label(sample[-1]["time"]),
            "patrimonio_usdt": result["equity"], "resultado_usdt": result["pnl"],
            "resultado_pct": stats["return_pct"], "caida_maxima_pct": result["max_drawdown_pct"],
            "operaciones_cerradas": stats["round_trips"], "aciertos_pct": stats["win_rate_pct"],
            "comisiones_usdt": stats["fees_usdt"], "btc_abierto": result["btc"],
            "referencia_15pct_usdt": round(hold_equity - INITIAL_CASH, 2),
        }
        rows.append(row)
        trades.extend({"periodo": i + 1, **trade} for trade in sim.trades)
        print(f"Periodo {i + 1}: {row['inicio_utc']}–{row['fin_utc']} | "
              f"{row['resultado_usdt']:+.2f} USDT | {row['operaciones_cerradas']} cerradas", flush=True)
    return rows, trades


def save_results(rows, trades, output):
    output.mkdir(parents=True, exist_ok=True)
    with (output / "comparacion_periodos.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with (output / "operaciones_por_periodo.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["periodo", "time", "side", "price", "btc", "fee_usdt", "reason"])
        writer.writeheader()
        writer.writerows(trades)
    columns = ["periodo", "inicio_utc", "fin_utc", "resultado_usdt", "caida_maxima_pct",
               "operaciones_cerradas", "aciertos_pct", "comisiones_usdt", "referencia_15pct_usdt", "btc_abierto"]
    labels = ["Tramo", "Inicio UTC", "Fin UTC", "Resultado USDT", "Caída máx. %",
              "Operaciones", "Aciertos %", "Comisiones USDT", "Referencia 15 % USDT", "BTC abierto"]
    header = "".join(f"<th>{html.escape(label)}</th>" for label in labels)
    body = "".join("<tr>" + "".join(f"<td>{html.escape(str(row[key]))}</td>" for key in columns)
                   + "</tr>" for row in rows)
    page = f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mrfresh Trading Floor — comparación v0.5</title><style>body{{font:16px system-ui;background:#0d1729;color:#e9f1ff;max-width:1250px;margin:45px auto;padding:0 20px}}h1{{color:#85e1db}}table{{border-collapse:collapse;width:100%;overflow:auto;display:block}}td,th{{padding:12px;border:1px solid #394a61;text-align:left;white-space:nowrap}}th{{background:#203551}}p{{line-height:1.6}}a{{color:#85e1db}}</style>
<h1>Mrfresh Trading Floor · v0.5</h1><p>BTC/USDT spot · tres períodos independientes de 120 días · 10.000 USDT virtuales al inicio de cada tramo · reglas idénticas a v0.4.</p><table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table>
<p>La referencia mantiene un 15 % del capital inicial en BTC durante cada tramo y descuenta la comisión de compra del 0,10 %. Se valora al cierre sin venta final, igual que una posición abierta en el simulador. No se suma el resultado de los tramos: cada uno empieza de nuevo.</p>
<p>Datos descargados de la API pública; ejecución ficticia. Las reglas no aprenden ni se optimizan entre tramos. No se simulan horquillas, deslizamiento normal ni impuestos. Estos resultados no predicen resultados futuros.</p>
<p><a href="comparacion_periodos.csv">Descargar comparativa CSV</a> · <a href="operaciones_por_periodo.csv">Descargar operaciones CSV</a></p></html>"""
    report = output / "informe_v05.html"
    report.write_text(page, encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description="Tres pruebas históricas independientes, sin órdenes reales")
    parser.add_argument("--end-date", default="2026-08-30", help="Final exclusivo UTC (AAAA-MM-DD)")
    parser.add_argument("--output", type=Path, default=HERE / "resultados_v05")
    args = parser.parse_args()
    candles = get_candles(args.end_date, args.output)
    rows, trades = run_comparison(candles)
    report = save_results(rows, trades, args.output)
    print(f"Informe guardado: {report.resolve()}", flush=True)


if __name__ == "__main__":
    main()
