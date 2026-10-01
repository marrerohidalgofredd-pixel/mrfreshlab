"""Selecciona un umbral con dos tramos y evalúa una sola vez el tercero."""
from __future__ import annotations

import csv
import html
from pathlib import Path

from app import Simulation, WARMUP
from comparar_periodos import EXTRA_DAYS, WINDOW_DAYS, WINDOWS, get_candles, period_label

HERE = Path(__file__).resolve().parent
END_DATE = "2025-08-30"  # un año anterior, no usado en el informe v0.5
OUTPUT = HERE / "resultados_v06"
MIN_TRAIN_TRADES = 10
CANDIDATES = (2, 3)


def segment(candles, index):
    if index not in (0, 1, 2):
        raise ValueError("El tramo debe estar entre 0 y 2")
    first = EXTRA_DAYS * 24 + index * WINDOW_DAYS * 24
    last = first + WINDOW_DAYS * 24
    sample = candles[first - WARMUP:last]
    if len(sample) != WARMUP + WINDOW_DAYS * 24:
        raise RuntimeError("Tramo histórico incompleto")
    return sample


def simulate(sample, threshold, period, phase):
    sim = Simulation(sample, f"{phase} {period}", consensus=threshold)
    result = sim.run_all()
    stats = result["analytics"]
    return {
        "fase": phase, "tramo": period, "votos_necesarios": threshold,
        "inicio_utc": period_label(sample[WARMUP]["time"]),
        "fin_utc": period_label(sample[-1]["time"]),
        "resultado_usdt": result["pnl"],
        "caida_maxima_pct": result["max_drawdown_pct"],
        "operaciones_cerradas": stats["round_trips"],
        "comisiones_usdt": stats["fees_usdt"],
        "btc_abierto": result["btc"],
    }


def select_rule(training):
    """Criterio fijo antes de observar el tramo reservado."""
    valid = {}
    for threshold in CANDIDATES:
        matches = [r for r in training if r["votos_necesarios"] == threshold]
        if len(matches) != 2:
            raise ValueError("Faltan los dos tramos de entrenamiento")
        if sum(r["operaciones_cerradas"] for r in matches) >= MIN_TRAIN_TRADES:
            valid[threshold] = sum(r["resultado_usdt"] for r in matches)
    if not valid:
        return 2, "Ninguna variante alcanzó diez cierres; se conserva la regla original."
    selected = max(valid, key=lambda t: (valid[t], -t))
    return selected, (f"Se escogió la suma mayor de los dos resultados iniciales "
                      f"entre reglas con al menos {MIN_TRAIN_TRADES} operaciones cerradas; "
                      "en caso de empate se prefiere la regla original.")


def evaluate(candles):
    training = [simulate(segment(candles, i), threshold, i + 1, "SELECCIÓN")
                for threshold in CANDIDATES for i in (0, 1)]
    chosen, rationale = select_rule(training)
    # La tercera ventana no es consultada hasta después de fijar 'chosen'.
    holdout = simulate(segment(candles, 2), chosen, 3, "COMPROBACIÓN")
    return chosen, rationale, training, holdout


def save_results(chosen, rationale, training, holdout, output):
    output.mkdir(parents=True, exist_ok=True)
    rows = training + [holdout]
    with (output / "reglas_y_comprobacion.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    columns = list(rows[0])
    table = "<tr>" + "".join(f"<th>{html.escape(col.replace('_', ' ').title())}</th>" for col in columns) + "</tr>"
    table += "".join("<tr>" + "".join(f"<td>{html.escape(str(row[col]))}</td>" for col in columns)
                     + "</tr>" for row in rows)
    content = f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Mrfresh v0.6: validar reglas</title>
<style>body{{font:16px system-ui;background:#0d1729;color:#e9f1ff;max-width:1200px;margin:45px auto;padding:0 20px}}h1{{color:#85e1db}}table{{border-collapse:collapse;display:block;overflow:auto}}td,th{{padding:12px;border:1px solid #394a61;white-space:nowrap}}th{{background:#203551}}p{{line-height:1.6}}a{{color:#85e1db}}</style>
<h1>Mrfresh Trading Floor · v0.6</h1><p>Umbral elegido: <strong>{chosen} votos</strong>. {html.escape(rationale)}</p>
<p>Los dos primeros tramos seleccionan entre exigir 2 o 3 votos al comité; el tercero comprueba la regla elegida después de la selección. Todos empiezan con 10.000 USDT virtuales. Período: septiembre de 2024 a agosto de 2025 (UTC).</p>
<table>{table}</table><p>El tercer tramo no participó en la selección de v0.6. Ningún tramo de este año se usó en la comparación v0.5. La muestra sigue siendo pequeña y una selección histórica no garantiza ganancias futuras.</p>
<p>Se conservan las comisiones simuladas, el tope de exposición y los límites de riesgo. No se modelan horquillas, deslizamiento normal ni impuestos. No hay órdenes reales ni aprendizaje automático.</p>
<a href="reglas_y_comprobacion.csv">Descargar tabla CSV</a></html>"""
    path = output / "informe_v06.html"
    path.write_text(content, encoding="utf-8")
    return path


def main():
    candles = get_candles(END_DATE, OUTPUT)
    chosen, rationale, training, holdout = evaluate(candles)
    report = save_results(chosen, rationale, training, holdout, OUTPUT)
    print(f"Umbral elegido con los tramos 1 y 2: {chosen} votos.")
    print(f"Tramo reservado 3: {holdout['resultado_usdt']:+.2f} USDT; "
          f"{holdout['operaciones_cerradas']} operaciones cerradas; "
          f"caída máxima {holdout['caida_maxima_pct']:.2f} %.")
    print(f"Informe guardado: {report.resolve()}")


if __name__ == "__main__":
    main()
