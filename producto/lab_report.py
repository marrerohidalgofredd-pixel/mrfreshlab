"""Standalone escaped HTML report. Does not publish votes or place orders."""
import html
from pathlib import Path
from research_lab import ROOT, build_lab

def render(result):
    esc=html.escape
    rows=''.join(f'<tr><td>{esc(r["name"])}</td><td>{esc(r["scenario"])}</td><td>{esc(r["window"])}</td><td>{r["return_pct"]:.2f}%</td><td>{r["max_drawdown_close_pct"]:.2f}%</td><td>{r["closed_trades"]}</td><td>{r["fees"]:.2f}</td></tr>' for r in result['runs'])
    curves=[]
    for r in result['runs']:
        if r['window']!='evaluacion' or r['scenario']!='base':continue
        values=[r['initial_cash']]+[x['equity'] for x in r['equity']]
        lo,hi=min(values),max(values);span=hi-lo or 1
        points=' '.join(f'{i*600/(len(values)-1):.2f},{120-(v-lo)*100/span:.2f}' for i,v in enumerate(values))
        curves.append(f'<article><h3>{esc(r["name"])}</h3><p>{lo:.2f}–{hi:.2f} USDT · escala propia</p><svg viewBox="0 0 600 140" role="img" aria-label="Capital virtual de {esc(r["name"])}"><polyline points="{points}" fill="none" stroke="#68e0be" stroke-width="2"/></svg></article>')
    limitations=''.join('<li>'+esc(s)+'</li>' for s in result['limitations'])
    d=result['dataset'];t=result['technical']
    tech=f'RSI {t["rsi"]:.2f} · ATR {t["atr14"]:.2f} · {esc(t["trend"]["diario"])} · {esc(t["date"])}' if 'rsi' in t else 'Datos diarios insuficientes'
    return f'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>MRFRESH v0.14 · Laboratorio histórico</title>
<style>body{{margin:0;background:#0b1625;color:#e6eef5;font:16px system-ui}}main{{max-width:1200px;margin:auto;padding:28px}}h1{{font-size:clamp(28px,5vw,44px)}}a{{color:#68e0be}}p,li{{line-height:1.6}}article,.box{{background:#13263a;border:1px solid #345069;border-radius:12px;padding:18px;margin:16px 0}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:18px}}svg{{width:100%}}.table{{overflow:auto}}table{{border-collapse:collapse;width:100%;white-space:nowrap}}td,th{{padding:12px;text-align:left;border-bottom:1px solid #345069}}.hash{{overflow-wrap:anywhere;font-size:12px}}.tag{{color:#68e0be}}</style>
<main><a href="/">← Oficina</a><p class="tag">PAPER_ONLY / INVESTIGACIÓN HISTÓRICA</p><h1>Laboratorio de estrategias</h1><p>BTCUSDT · cuatro reglas · dos ventanas · dos escenarios de costes.</p>
<div class="box"><strong>{esc(d['source_label'])}</strong><p>{esc(d['start'])} → {esc(d['end_exclusive'])} (fin exclusivo)<br>{d['candles']} velas horarias / {d['daily_bars']} días completos. Fuente no contrastada de nuevo con el proveedor.</p><p class="hash">SHA-256: {d['sha256']}</p><a href="/api/lab">Datos JSON</a> · <a href="/laboratorio/operaciones.csv">Operaciones CSV</a></div>
<h2>Evaluación · evolución de capital virtual</h2><p>Cada curva utiliza su propia escala vertical. Capital inicial: 10.000 USDT; no es un saldo real.</p><div class="grid">{''.join(curves)}</div>
<h2>Comparación completa</h2><div class="table"><table><thead><tr><th>Regla</th><th>Costes</th><th>Ventana</th><th>Retorno neto</th><th>Caída máxima al cierre</th><th>Operaciones</th><th>Comisiones USDT</th></tr></thead><tbody>{rows}</tbody></table></div>
<div class="box"><h2>Lectura técnica del histórico</h2><p>{tech}</p><p>Patrones estacionales: pendiente, requiere 500 días; disponibles {d['daily_bars']}. Riesgo de cartera real: pendiente. El laboratorio calcula riesgo de cuentas virtuales separadas y no autoriza operaciones del Council.</p></div>
<h2>Cómo interpretar los resultados</h2><ul>{limitations}<li>Entrada al inicio de la siguiente vela; stops con deslizamiento y comisiones. La salida intravela usa el mínimo observado y no dispone de hora exacta.</li><li>Ruptura: máximo de 20 velas; tendencia: SMA20/SMA100; reversión: 1,5 desviaciones bajo SMA20; combinación: dos votos de tres.</li></ul></main></html>'''

def generate():
    dest=ROOT/'data/laboratorio'
    result=build_lab(destination=dest)
    (dest/'informe.html').write_text(render(result),encoding='utf-8')
    print(f'16 comparaciones guardadas en {dest}')
    return result

if __name__=='__main__':generate()
