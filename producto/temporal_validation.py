"""Offline development walk-forward. Never approves a strategy or opens orders."""
from __future__ import annotations
import argparse
import calendar
from dataclasses import asdict, replace
from datetime import datetime, timezone
import hashlib
import html
import json
from pathlib import Path
from research_lab import Config, HOUR, SOURCE, STRATEGIES, opinions, simulate, validate

PROTOCOL = 'MRFRESH-RESEARCH-GATE-2-60M'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False,
                                    separators=(',', ':')).encode()).hexdigest()


def month_shift(timestamp, months):
    dt = datetime.fromtimestamp(timestamp / 1000, timezone.utc)
    year, month = divmod(dt.year * 12 + dt.month - 1 + months, 12)
    return int(dt.replace(year=year, month=month + 1,
                          day=min(dt.day, calendar.monthrange(year, month + 1)[1])).timestamp() * 1000)


def iso(timestamp):
    return datetime.fromtimestamp(timestamp / 1000, timezone.utc).isoformat()


def plan(candles):
    validate(candles)
    first, end = candles[0]['time'], candles[-1]['time'] + HOUR
    result = {'protocol': PROTOCOL, 'available_start': iso(first), 'available_end': iso(end),
              'available_days': len(candles) / 24, 'required_months': 60,
              'status': 'EVIDENCIA_INSUFICIENTE', 'windows': [], 'folds': [],
              'reason': 'Se requieren 60 meses consecutivos; no se acorta el protocolo.'}
    if end < month_shift(first, 60):
        return result
    validation_start, final_start = month_shift(end, -24), month_shift(end, -12)
    # End-of-month clamping must not silently shorten the development allocation.
    if validation_start < month_shift(first, 36):
        result['reason'] = 'Las fechas de calendario no dejan 36 meses completos de desarrollo.'
        return result
    def index(t):
        return int((t - first) // HOUR)
    for name, a, b in [('desarrollo', first, validation_start),
                       ('validacion_reservada', validation_start, final_start),
                       ('final_reservado', final_start, end)]:
        result['windows'].append({'name': name, 'start': index(a), 'end': index(b),
                                  'start_time': iso(a), 'end_exclusive': iso(b)})
    for n in range(8):
        a = month_shift(validation_start, -24 + n * 3)
        b = month_shift(validation_start, -21 + n * 3)
        result['folds'].append({'train_start': 101, 'train_end': index(a),
                                'test_start': index(a), 'test_end': index(b)})
    result.update(status='PLAN_TEMPORAL_DISPONIBLE', reason='Calendario suficiente; no acredita independencia ni calidad del proveedor.')
    return result


def candidates():
    return [{'id': f'{strategy}-{stop:g}', 'strategy': strategy,
             'config': asdict(replace(Config(), stop_atr=stop))}
            for strategy in STRATEGIES for stop in (1.5, 2., 2.5)]


def validate_candidates(items):
    if not isinstance(items, list) or not 1 <= len(items) <= 12:
        raise ValueError('Se permiten entre 1 y 12 configuraciones predefinidas')
    ids, configurations = set(), set()
    for item in items:
        if not isinstance(item, dict) or set(item) != {'id', 'strategy', 'config'}:
            raise ValueError('Ficha de configuración inválida')
        if not isinstance(item['id'], str) or not item['id'].strip() or item['id'] in ids:
            raise ValueError('ID vacío o duplicado')
        if item['strategy'] not in STRATEGIES or set(item['config']) != set(asdict(Config())):
            raise ValueError('Estrategia/configuración incompleta')
        signature = digest([item['strategy'], item['config']])
        if signature in configurations:
            raise ValueError('Configuración duplicada con distinto nombre')
        # Reuse the engine's actual constraints, without access to market prices.
        sample = [{'time': 1609459200000 + i * HOUR, 'open': 100., 'high': 101.,
                   'low': 99., 'close': 100., 'volume': 1.} for i in range(201)]
        simulate(sample, item['strategy'], 101, 102, config=Config(**item['config']))
        ids.add(item['id']); configurations.add(signature)


def run_fold(candles, items, fold):
    """Fit on a strict prefix; evaluate only its chosen candidate, starting flat."""
    validate_candidates(items)
    if set(fold) != {'train_start', 'train_end', 'test_start', 'test_end'}:
        raise ValueError('Ventana incompleta')
    if any(type(v) is not int for v in fold.values()):
        raise ValueError('Índices enteros requeridos')
    a, b, c, d = (fold[k] for k in ('train_start', 'train_end', 'test_start', 'test_end'))
    if not 101 <= a < b <= c < d <= len(candles) or b < 201:
        raise ValueError('Ventanas solapadas o insuficientes')
    training = candles[:b]
    validate(training)
    signals = [opinions(training, i) for i in range(b)]
    trials = []
    for item in items:
        result = simulate(training, item['strategy'], a, b,
                          config=Config(**item['config']), signals=signals, liquidate=True)
        trials.append({'id': item['id'], 'config': item, 'result': result})
    eligible = [trial for trial in trials if trial['result']['closed_trades'] > 0
                and trial['result']['return_pct'] > 0 and not trial['result']['risk_blocked']
                and trial['result']['max_drawdown_close_pct'] <= 10]
    # Fixed ranking, determined before seeing the evaluation period. Lexical tie-break.
    eligible.sort(key=lambda t: (-t['result']['return_pct'], t['id']))
    chosen = eligible[0]['config'] if eligible else None
    decision = {'selected': chosen, 'train_data_sha256': digest(training),
                'candidate_set_sha256': digest(items), 'fold': fold,
                'selection_rule': 'positive net return, closed trades, no block, close DD <=10%; highest net return; lexical ID tie-break'}
    decision_hash = digest(decision)  # Captured before evaluating test prices.
    evaluation = None
    if chosen:
        testing = candles[:d]
        validate(testing)
        evaluation = simulate(testing, chosen['strategy'], c, d,
                              config=Config(**chosen['config']), liquidate=True)
    return {'decision': decision, 'decision_sha256': decision_hash, 'trials': trials,
            'evaluation': evaluation, 'action': 'EVALUATED' if chosen else 'NO_OPERAR',
            'boundary_policy': 'start flat; close all positions with costs at window end; past-only indicator warmup',
            'scope': 'development diagnostic; no approval; independent virtual balances per fold'}


def assess(source=SOURCE, *, run_development=False):
    raw = Path(source).read_bytes()
    candles = json.loads(raw)
    schedule = plan(candles)
    result = {'version': '0.26', 'mode': 'PAPER_ONLY', 'status': 'EVIDENCIA_INSUFICIENTE',
              'source_file': Path(source).name, 'source_sha256': hashlib.sha256(raw).hexdigest(),
              'engine_sha256': hashlib.sha256(Path(__file__).with_name('research_lab.py').read_bytes()).hexdigest(),
              'validator_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'plan': schedule, 'candidates': candidates(), 'fold_results': [],
              'final_evaluated': False, 'live_orders_enabled': False,
              'limitations': ['El histórico BTC recuperado ya fue utilizado: no es una muestra final nueva.',
                  'No se verifica independencia por tener más meses ni por cambiar el archivo.',
                  'Faltan proveedor/costes comprobados y aplicación completa de A-03.',
                  'Se lee el archivo para comprobar integridad; todavía no existe un almacén sellado de datos finales.',
                  'No hay purga de etiquetas de modelos ML: estas plantillas no entrenan etiquetas.',
                  'Las liquidaciones en límites son una simplificación; no se arrastra PnL ni posiciones.',
                  'Esta comprobación aislada no registra ensayos; el nuevo registro persistente está en Campañas.']}
    if run_development and schedule['status'] == 'PLAN_TEMPORAL_DISPONIBLE':
        # Reserve the validation and final windows: no performance is computed there.
        for fold in schedule['folds']:
            result['fold_results'].append(run_fold(candles, result['candidates'], fold))
    return result


def render(report):
    p = report['plan']
    rows = ''.join('<tr><td>'+html.escape(w['name'])+'</td><td>'+html.escape(w['start_time'])+
                   '</td><td>'+html.escape(w['end_exclusive'])+'</td></tr>' for w in p['windows'])
    notes = ''.join('<li>'+html.escape(x)+'</li>' for x in report['limitations'])
    return f'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MRFRESHlab · Validación temporal</title><style>body{{background:#111827;color:#edf2f7;font:17px/1.6 system-ui;margin:0}}main{{max-width:950px;margin:auto;padding:28px}}a{{color:#8ddcff}}section{{background:#1e293b;padding:24px;border-radius:16px;margin:20px 0}}h1{{line-height:1.2}}.state{{color:#fbbf24}}table{{width:100%;font-size:14px}}td{{padding:8px;overflow-wrap:anywhere}}.table{{overflow:auto}}code{{overflow-wrap:anywhere}}</style>
<main><a href="/">Volver a la oficina</a> · <a href="/campanas">Campañas</a><h1>Validación temporal</h1><p>MRFRESHlab v0.26 · Investigación histórica · Dinero real deshabilitado</p>
<section><h2 class="state">Evidencia insuficiente</h2><p>{html.escape(p['reason'])}</p><p>Disponible: <strong>{p['available_days']:.1f} días</strong>. Requerido: <strong>60 meses</strong>.</p><p>Periodo: {html.escape(p['available_start'])} → {html.escape(p['available_end'])}.</p></section>
<section><h2>Cómo se separan las pruebas</h2><p>Desarrollo: al menos 36 meses. Validación: 12 meses. Evaluación final: otros 12 meses.</p><p>Durante desarrollo, cada selección utiliza solo el pasado y se comprueba en el trimestre siguiente. Las posiciones se cierran al terminar cada ventana, con costes.</p><p>Etapas de desarrollo ejecutadas en este informe: {len(report['fold_results'])}. Evaluación final: no ejecutada.</p><div class="table"><table>{rows}</table></div></section>
<section><h2>Qué falta y qué no demuestra</h2><ul>{notes}</ul><p>Este informe no cambia las aprobaciones del catálogo ni autoriza una estrategia.</p></section>
<p>Fuente: {html.escape(report['source_file'])}<br>Huella del archivo: <code>{report['source_sha256']}</code></p></main></html>'''


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, default=SOURCE)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--run-development', action='store_true')
    args = parser.parse_args()
    # Additive reports: never overwrite a previous experiment.
    args.output.mkdir(parents=True, exist_ok=False)
    report = assess(args.source, run_development=args.run_development)
    (args.output / 'informe.json').write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
    (args.output / 'informe.html').write_text(render(report), encoding='utf-8')
    print(report['status'], report['plan']['reason'])
