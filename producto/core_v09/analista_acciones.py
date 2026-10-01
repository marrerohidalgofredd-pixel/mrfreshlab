"""Bot explicable de análisis de acciones con velas diarias cerradas."""
from __future__ import annotations

import argparse
import csv
import html
import io
import json
import math
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import mean, pstdev
from urllib.parse import urlencode
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
MIN_BARS = 260


def download_stooq(symbol):
    if not re.fullmatch(r"[A-Za-z0-9^._-]{1,24}", symbol):
        raise ValueError("Símbolo no válido; ejemplo: AAPL.US")
    end = date.today()
    start = end - timedelta(days=1100)
    query = urlencode({"s": symbol.lower(), "i": "d", "d1": start.strftime("%Y%m%d"),
                       "d2": end.strftime("%Y%m%d")})
    req = Request("https://stooq.com/q/d/l/?" + query,
                  headers={"User-Agent": "Mozilla/5.0 MrfreshTradingFloor/0.8"})
    with urlopen(req, timeout=25) as response:
        return response.read(3_000_000).decode("utf-8-sig")


def read_bars(raw, *, today=None):
    """Descarta la sesión de hoy: podría no haber cerrado todavía."""
    current = today or datetime.now(timezone.utc).date()
    reader = csv.DictReader(io.StringIO(raw))
    if reader.fieldnames is None:
        raise ValueError("CSV vacío")
    columns = {col.strip().lower(): col for col in reader.fieldnames}
    required = ("date", "open", "high", "low", "close", "volume")
    if any(col not in columns for col in required):
        raise ValueError("El CSV debe tener Date,Open,High,Low,Close,Volume")
    bars = []
    for n, row in enumerate(reader, start=2):
        try:
            day = date.fromisoformat(row[columns["date"]].strip())
            values = {key: float(row[columns[key]]) for key in required[1:]}
        except (KeyError, ValueError, TypeError) as exc:
            raise ValueError(f"Fila {n}: fecha o precio inválido") from exc
        if day > current:
            raise ValueError(f"Fila {n}: fecha futura")
        if day == current:
            continue
        if (not all(math.isfinite(v) for v in values.values()) or values["low"] <= 0
                or values["low"] > min(values["open"], values["close"])
                or values["high"] < max(values["open"], values["close"])
                or values["volume"] < 0):
            raise ValueError(f"Fila {n}: OHLCV inconsistente")
        if bars and day <= bars[-1]["date"]:
            raise ValueError("Fechas duplicadas o fuera de orden: ordena el CSV de antiguo a reciente")
        bars.append({"date": day, **values})
    if len(bars) < MIN_BARS:
        raise ValueError(f"Se necesitan al menos {MIN_BARS} sesiones cerradas; hay {len(bars)}")
    return bars


def ema_series(values, period):
    alpha = 2 / (period + 1)
    out = [values[0]]
    for value in values[1:]:
        out.append(alpha * value + (1 - alpha) * out[-1])
    return out


def rsi_wilder(values, period=14):
    changes = [b - a for a, b in zip(values, values[1:])]
    gains = [max(x, 0) for x in changes]
    losses = [max(-x, 0) for x in changes]
    gain, loss = mean(gains[:period]), mean(losses[:period])
    for up, down in zip(gains[period:], losses[period:]):
        gain = (gain * (period - 1) + up) / period
        loss = (loss * (period - 1) + down) / period
    return 100 - 100 / (1 + gain / loss) if loss else (100 if gain else 50)


def atr_wilder(bars, period=14):
    tr = [max(b["high"] - b["low"], abs(b["high"] - a["close"]),
              abs(b["low"] - a["close"])) for a, b in zip(bars, bars[1:])]
    out = mean(tr[:period])
    for value in tr[period:]:
        out = (out * (period - 1) + value) / period
    return out


def aggregate_closes(bars, kind):
    groups = {}
    for bar in bars:
        day = bar["date"]
        key = day.isocalendar()[:2] if kind == "semana" else (day.year, day.month)
        groups[key] = bar["close"]
    return list(groups.values())


def direction(closes, fast, slow):
    fast_ema, slow_ema = ema_series(closes, fast), ema_series(closes, slow)
    if closes[-1] > slow_ema[-1] and fast_ema[-1] > slow_ema[-1] and slow_ema[-1] > slow_ema[-2]:
        return "alcista"
    if closes[-1] < slow_ema[-1] and fast_ema[-1] < slow_ema[-1] and slow_ema[-1] < slow_ema[-2]:
        return "bajista"
    return "lateral/mixta"


def pivots(bars, side, width=3):
    key = "low" if side == "support" else "high"
    values = [b[key] for b in bars]
    return [(i, values[i]) for i in range(width, len(values)-width)
            if (values[i] == min(values[i-width:i+width+1]) if side == "support"
                else values[i] == max(values[i-width:i+width+1]))]


def level(bars, current, side):
    candidates = [x for _, x in pivots(bars[-120:], side)
                  if (x < current if side == "support" else x > current)]
    if candidates:
        return max(candidates) if side == "support" else min(candidates)
    fallback = [b["low"] if side == "support" else b["high"] for b in bars[-60:-1]]
    eligible = [x for x in fallback if x < current] if side == "support" else [x for x in fallback if x > current]
    return (max(eligible) if side == "support" else min(eligible)) if eligible else None


def pattern(bars, current):
    previous = bars[-21:-1]
    if current > max(b["high"] for b in previous):
        return "Ruptura confirmada al cierre sobre el máximo de las 20 sesiones previas"
    if current < min(b["low"] for b in previous):
        return "Pérdida confirmada al cierre bajo el mínimo de las 20 sesiones previas"
    for side, name in (("resistance", "posible doble techo"), ("support", "posible doble suelo")):
        points = pivots(bars[-80:], side)
        if len(points) >= 2:
            (i, a), (j, b) = points[-2:]
            if 5 <= j-i <= 45 and abs(a-b) / mean((a,b)) <= .015:
                return name + " (sin ruptura de la línea de confirmación)"
    return "Sin patrón de ruptura o doble giro confirmado por estas reglas"


def metric(bars, *, today=None):
    current_day = today or datetime.now(timezone.utc).date()
    closes = [b["close"] for b in bars]
    last = bars[-1]
    current = closes[-1]
    atr = atr_wilder(bars)
    sma = {n: mean(closes[-n:]) for n in (50, 100, 200)}
    previous_sma = {n: mean(closes[-n-1:-1]) for n in (50, 100, 200)}
    crosses = []
    for fast, slow in ((50,100), (50,200), (100,200)):
        if previous_sma[fast] <= previous_sma[slow] and sma[fast] > sma[slow]:
            crosses.append(f"Cruce alcista SMA{fast}/SMA{slow} en la última sesión")
        if previous_sma[fast] >= previous_sma[slow] and sma[fast] < sma[slow]:
            crosses.append(f"Cruce bajista SMA{fast}/SMA{slow} en la última sesión")
    ema12, ema26 = ema_series(closes,12), ema_series(closes,26)
    macd_values = [a-b for a,b in zip(ema12,ema26)]
    signal = ema_series(macd_values,9)[-1]
    macd = macd_values[-1]
    bb_mid, bb_sigma = mean(closes[-20:]), pstdev(closes[-20:])
    weekly, monthly = aggregate_closes(bars,"semana"), aggregate_closes(bars,"mes")
    trends = {"diario": direction(closes,20,50),
              "semanal": direction(weekly,8,20) if len(weekly)>=21 else "datos insuficientes",
              "mensual": direction(monthly,3,6) if len(monthly)>=7 else "datos insuficientes"}
    support, resistance = level(bars,current,"support"), level(bars,current,"resistance")
    low90, high90 = min(b["low"] for b in bars[-90:]), max(b["high"] for b in bars[-90:])
    rising = trends["semanal"] != "bajista"
    fib = {str(int(ratio*1000)/10): (high90-(high90-low90)*ratio if rising else low90+(high90-low90)*ratio)
           for ratio in (.236,.382,.5,.618,.786)}
    volumes = [b["volume"] for b in bars]
    vol_ratio = volumes[-1] / mean(volumes[-21:-1]) if mean(volumes[-21:-1]) else 0
    up_volume = sum(b["volume"] for a,b in zip(bars[-21:-1], bars[-20:]) if b["close"]>a["close"])
    down_volume = sum(b["volume"] for a,b in zip(bars[-21:-1], bars[-20:]) if b["close"]<a["close"])
    returns = [math.log(b/a) for a,b in zip(closes[-61:-1],closes[-60:])]
    vol20, vol60 = pstdev(returns[-20:])*math.sqrt(252), pstdev(returns)*math.sqrt(252)
    slope20 = (closes[-1]/closes[-21]-1)*100
    rsi = rsi_wilder(closes)
    score = sum(t == "alcista" for t in trends.values()) - sum(t == "bajista" for t in trends.values())
    score += (1 if current > sma[200] else -1)
    score += (1 if macd > signal else -1)
    score += (1 if 45 <= rsi <= 70 else (-1 if rsi > 75 or rsi < 35 else 0))
    score += (1 if vol_ratio > 1.2 and up_volume > down_volume else 0)
    stale = (current_day-last["date"]).days > 7
    # El disparador exige superar una resistencia reciente; ejecución condicional.
    entry = max(current, max(b["high"] for b in bars[-21:-1])) + .1*atr
    stop = min(entry-2*atr, support-.3*atr) if support else entry-2*atr
    risk = entry-stop
    target = entry+2*risk
    obstacle = min((b["high"] for b in bars[-120:-1] if b["high"]>entry), default=None)
    if obstacle is not None:
        target = min(target, obstacle)
    rr = (target-entry)/risk if risk>0 else 0
    if stale or trends["diario"] == "datos insuficientes":
        conviction = "neutral"
    elif score >= 5 and rr >= 2:
        conviction = "compra fuerte"
    elif score >= 3 and rr >= 1.5:
        conviction = "compra"
    elif score <= -5:
        conviction = "venta fuerte"
    elif score <= -3:
        conviction = "venta"
    else:
        conviction = "neutral"
    actionable = conviction in ("compra fuerte", "compra") and not stale
    return {"date":last["date"].isoformat(),"price":current,"bars":len(bars),"stale":stale,
            "trend":trends,"sma":sma,"crosses":crosses,"rsi":rsi,"macd":macd,
            "macd_signal":signal,"bb_mid":bb_mid,"bb_upper":bb_mid+2*bb_sigma,
            "bb_lower":bb_mid-2*bb_sigma,"volume_ratio":vol_ratio,
            "up_volume":up_volume,"down_volume":down_volume,
            "support":support,"resistance":resistance,"fib":fib,
            "swing_low":low90,"swing_high":high90,"pattern":pattern(bars,current),
            "atr14":atr,"vol20":vol20,"vol60":vol60,"return20_pct":slope20,
            "entry":entry,"stop":stop,"target":target,"rr":rr,
            "score":score,"conviction":conviction,"actionable":actionable,
            "obstacle":obstacle}


def render(symbol, currency, source, m):
    h = html.escape
    fmt = lambda x: "Sin nivel calculable" if x is None else f"{x:,.2f} {h(currency)}"
    status = "PLAN CONDICIONAL DE COMPRA" if m["actionable"] else "OBSERVACIÓN: SIN NUEVA COMPRA"
    why = ("Datos de más de siete días: actualiza las velas antes de considerar una entrada."
           if m["stale"] else "La calificación combina tendencias, medias, MACD, RSI, volumen y relación riesgo/beneficio. Es una regla descriptiva, no una probabilidad de acierto.")
    fib_rows = "".join(f"<tr><th>{h(k)} %</th><td>{fmt(v)}</td></tr>" for k,v in m["fib"].items())
    crosses = "; ".join(m["crosses"]) or "Sin cruces de SMA50/100/200 en la última sesión"
    pressure = "predominio comprador" if m["up_volume"]>m["down_volume"] else "predominio vendedor" if m["up_volume"]<m["down_volume"] else "equilibrio"
    rsi_text = "sobrecompra" if m["rsi"]>70 else "sobreventa" if m["rsi"]<30 else "zona intermedia"
    macd_text = "impulso positivo" if m["macd"]>m["macd_signal"] else "impulso débil/negativo"
    bb_text = "encima de la banda" if m["price"]>m["bb_upper"] else "debajo de la banda" if m["price"]<m["bb_lower"] else "dentro de las bandas"
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Ficha técnica {h(symbol)}</title>
<style>body{{font:16px system-ui;background:#0d1729;color:#e9f1ff;max-width:1050px;margin:32px auto;padding:0 20px}}h1,h2{{color:#85e1db}}section{{background:#172740;border:1px solid #354d6a;border-radius:12px;padding:18px;margin:16px 0}}table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #3b4f66;padding:9px;text-align:left}}.lead{{font-size:22px;font-weight:bold}}.muted{{color:#b9c8d8}}.tag{{display:inline-block;background:#254258;padding:7px 12px;border-radius:7px}}p{{line-height:1.55}}</style>
<h1>Ficha profesional · {h(symbol)}</h1><p class="muted">Bot responsable: Analista de Acciones · Mrfresh Trading Floor v0.8 · Fuente: {h(source)} · Moneda declarada: {h(currency)}</p>
<section><div class="lead">{h(m['conviction'].upper())} · {h(status)}</div><p>Última sesión cerrada: {h(m['date'])} · cierre {fmt(m['price'])} · {m['bars']} sesiones disponibles · informe generado {generated}.</p><p>{h(why)}</p></section>
<section><h2>Dirección y niveles</h2><table><tr><th>Diario</th><td>{h(m['trend']['diario'])}</td><th>Semanal</th><td>{h(m['trend']['semanal'])}</td><th>Mensual</th><td>{h(m['trend']['mensual'])}</td></tr><tr><th>Soporte</th><td>{fmt(m['support'])}</td><th>Resistencia</th><td colspan="3">{fmt(m['resistance'])}</td></tr><tr><th>SMA50</th><td>{fmt(m['sma'][50])}</td><th>SMA100</th><td>{fmt(m['sma'][100])}</td><th>SMA200</th><td>{fmt(m['sma'][200])}</td></tr></table><p>{h(crosses)}. Los niveles provienen de pivotes de las últimas 120 sesiones; pueden cambiar en el próximo cierre.</p></section>
<section><h2>Indicadores</h2><p>RSI(14): <b>{m['rsi']:.1f}</b> ({rsi_text}). MACD(12,26,9): <b>{m['macd']:.3f}</b>; señal {m['macd_signal']:.3f} ({macd_text}). Bandas de Bollinger(20, 2σ): inferior {fmt(m['bb_lower'])}, media {fmt(m['bb_mid'])}, superior {fmt(m['bb_upper'])}; el cierre está {bb_text}.</p><p>Volumen: {m['volume_ratio']:.2f} veces la media de 20 sesiones. En 20 sesiones, el volumen de días alcistas fue {m['up_volume']:,.0f} frente a {m['down_volume']:,.0f} en días bajistas ({pressure}). Es una aproximación basada en velas: <b>no revela el flujo real de compradores y vendedores</b>.</p><p>ATR(14): {fmt(m['atr14'])}. Volatilidad anualizada: 20 sesiones {m['vol20']:.1%}, 60 sesiones {m['vol60']:.1%}. Variación de 20 sesiones: {m['return20_pct']:+.2f} %. Son estadísticas descriptivas.</p></section>
<section><h2>Patrón y Fibonacci</h2><p>{h(m['pattern'])}. Rango observado de 90 sesiones: {fmt(m['swing_low'])}–{fmt(m['swing_high'])}. Retrocesos {"desde el máximo" if m['trend']['semanal']!='bajista' else 'desde el mínimo'}:</p><table>{fib_rows}</table><p>Zona a vigilar: 38,2 % a 61,8 %. Son referencias geométricas, no zonas de rebote garantizadas; exigir confirmación al cierre.</p></section>
<section><h2>Plan de trading condicionado</h2><p><span class="tag">{h(status)}</span></p><table><tr><th>Disparador de entrada</th><td>{fmt(m['entry'])} después de cierre diario por encima del máximo previo de 20 sesiones; comprobar precio y volumen nuevos</td></tr><tr><th>Stop orientativo</th><td>{fmt(m['stop'])} (por debajo del soporte o a 2 ATR; saltos pueden empeorarlo)</td></tr><tr><th>Objetivo orientativo</th><td>{fmt(m['target'])} (hasta 2R, limitado por obstáculo previo si existe)</td></tr><tr><th>Riesgo/beneficio bruto</th><td>1 : {m['rr']:.2f} antes de comisiones y deslizamiento</td></tr></table><p>{'Se puede vigilar el disparador; no supone una orden automática.' if m['actionable'] else 'No abrir nueva posición con esta evaluación. Los niveles son referencias para observar, no una señal activa.'}</p></section>
<p class="muted">Precios calculados con OHLCV diario de la fuente indicada; verifica moneda, ajustes por splits/dividendos y actualidad. No hay libro de órdenes, análisis fundamental ni modelo entrenado. La calificación es heurística y no valida rentabilidad. No se ejecutan órdenes reales.</p></html>"""


def main():
    parser = argparse.ArgumentParser(description="Ficha de análisis de acciones; no envía órdenes")
    parser.add_argument("symbol", nargs="?", help="Símbolo de Stooq, por ejemplo AAPL.US")
    parser.add_argument("--csv", type=Path, help="CSV propio Date,Open,High,Low,Close,Volume")
    parser.add_argument("--currency", help="Moneda declarada de los precios")
    args = parser.parse_args()
    symbol = (args.symbol or input("Símbolo de la acción (ejemplo AAPL.US): ").strip()).upper()
    if not re.fullmatch(r"[A-Z0-9^._-]{1,24}", symbol):
        parser.error("Símbolo no válido")
    source = f"CSV local: {args.csv.name}" if args.csv else f"Stooq, {symbol}, OHLCV diario"
    currency = args.currency or ("USD" if symbol.endswith(".US") and not args.csv else "MONEDA NO VERIFICADA")
    raw = args.csv.read_text(encoding="utf-8-sig") if args.csv else download_stooq(symbol)
    bars = read_bars(raw)
    result = metric(bars)
    output = HERE / "fichas_acciones"
    output.mkdir(exist_ok=True)
    safe = re.sub(r"[^A-Z0-9._-]", "_", symbol)
    path = output / f"ficha_{safe}.html"
    path.write_text(render(symbol,currency,source,result),encoding="utf-8")
    (output / f"ficha_{safe}.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Ficha: {path.resolve()}")
    print(f"{symbol}: {result['conviction'].upper()}, cierre {result['price']:.2f} de {result['date']}.")
    if result["stale"]:
        print("Datos antiguos: no hay entrada activa.")
    if args.symbol is None:
        import webbrowser
        webbrowser.open(path.resolve().as_uri())
    return path


if __name__ == "__main__":
    main()
