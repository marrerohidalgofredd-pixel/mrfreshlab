"""Prueba sensibilidad a costes en las seis ventanas históricas ya descargadas."""
from __future__ import annotations

import csv
import html
from pathlib import Path

from app import Simulation
from comparar_periodos import get_candles, period_label
from validar_reglas import segment
from app import WARMUP

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "resultados_v07"
DATA = (("2024-25", "2025-08-30", HERE / "resultados_v06"),
        ("2025-26", "2026-08-30", HERE / "resultados_v05"))
SCENARIOS = (("base", 0.001, 0.0),
             ("deslizamiento_005", 0.001, 0.0005),
             ("coste_elevado", 0.002, 0.001))


def calculate(datasets):
    rows = []
    for scenario, fee, slip in SCENARIOS:
        for year, candles in datasets:
            for i in range(3):
                sample = segment(candles, i)
                sim = Simulation(sample, scenario, consensus=2,
                                 fee_rate=fee, slippage_rate=slip)
                result = sim.run_all()
                rows.append({"escenario": scenario, "año": year, "tramo": i + 1,
                             "inicio_utc": period_label(sample[WARMUP]["time"]),
                             "fin_utc": period_label(sample[-1]["time"]),
                             "comision_por_lado_pct": round(fee * 100, 3),
                             "deslizamiento_por_lado_pct": round(slip * 100, 3),
                             "resultado_usdt": result["pnl"],
                             "caida_maxima_pct": result["max_drawdown_pct"],
                             "operaciones_cerradas": result["analytics"]["round_trips"],
                             "comisiones_usdt": result["analytics"]["fees_usdt"],
                             "btc_abierto": result["btc"]})
    return rows


def summarize(rows):
    out = []
    for scenario, fee, slip in SCENARIOS:
        matches = [r for r in rows if r["escenario"] == scenario]
        out.append({"escenario": scenario, "comision_pct": round(fee * 100, 3),
                    "deslizamiento_pct": round(slip * 100, 3),
                    "ventanas_positivas": sum(r["resultado_usdt"] > 0 for r in matches),
                    "ventanas_total": len(matches),
                    "media_resultado_usdt": round(sum(r["resultado_usdt"] for r in matches) / len(matches), 2),
                    "peor_caida_pct": min(r["caida_maxima_pct"] for r in matches)})
    return out


def table(rows):
    fields = list(rows[0])
    head = "".join(f"<th>{html.escape(k.replace('_',' ').title())}</th>" for k in fields)
    body = "".join("<tr>" + "".join(f"<td>{html.escape(str(row[k]))}</td>" for k in fields) + "</tr>" for row in rows)
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def write_csv(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def save(rows, summary):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    write_csv(OUTPUT / "escenarios_por_tramo.csv", rows)
    write_csv(OUTPUT / "resumen_costes.csv", summary)
    content = f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Mrfresh v0.7: costes</title>
<style>body{{font:16px system-ui;background:#0d1729;color:#e9f1ff;max-width:1300px;margin:45px auto;padding:0 20px}}h1{{color:#85e1db}}table{{border-collapse:collapse;display:block;overflow:auto;margin:18px 0 35px}}td,th{{padding:12px;border:1px solid #394a61;white-space:nowrap}}th{{background:#203551}}p{{line-height:1.6}}a{{color:#85e1db}}</style>
<h1>Mrfresh Trading Floor · v0.7</h1><p>La misma regla original de dos votos en seis ventanas históricas independientes. Tres escenarios hipotéticos de costes por cada compra y venta.</p>
<h2>Resumen</h2>{table(summary)}<p>La media es la media de seis cuentas ficticias reiniciadas; no representa una cuenta continua. «Peor caída» es el menor valor entre las seis caídas máximas observadas por escenario.</p>
<h2>Detalle por tramo</h2>{table(rows)}<p>Comisión y deslizamiento se cargan a cada operación. En una compra el deslizamiento encarece el precio; en una venta lo abarata. Los stops intravela también tienen deslizamiento. Son hipótesis: no se conoce la trayectoria real dentro de la vela ni se modelan horquillas, liquidez, restricciones de tamaño e impuestos. No hay órdenes reales.</p>
<p><a href="resumen_costes.csv">Resumen CSV</a> · <a href="escenarios_por_tramo.csv">Detalle CSV</a></p></html>"""
    report = OUTPUT / "informe_v07.html"
    report.write_text(content, encoding="utf-8")
    return report


def main():
    datasets = [(year, get_candles(end, folder)) for year, end, folder in DATA]
    rows = calculate(datasets)
    summary = summarize(rows)
    report = save(rows, summary)
    for result in summary:
        print(f"{result['escenario']}: media {result['media_resultado_usdt']:+.2f} USDT, "
              f"{result['ventanas_positivas']}/{result['ventanas_total']} ventanas positivas", flush=True)
    print(f"Informe guardado: {report.resolve()}", flush=True)


if __name__ == "__main__":
    main()
