"""Registered diagnostic of development data only; separate from research campaigns."""
from dataclasses import asdict
import hashlib,html,json
from pathlib import Path
from research_gap import Config,STRATEGIES,simulate

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data/history/BTCUSDT_1h_2022-09_2026-08'

def write(path,value):
    temporary=path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    temporary.replace(path)

def build(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    raw=(DATA/'candles.json').read_bytes();manifest=json.loads((DATA/'manifest.json').read_bytes())
    if hashlib.sha256(raw).hexdigest()!=manifest['normalized_sha256']:raise ValueError('Fuente alterada')
    # Fixed dates recorded before metrics: first 24 months only.
    end=1725148800000  # 2024-09-01 00:00 UTC
    data=[b for b in json.loads(raw) if b['time']<end]
    partial=[b['open_time_ms'] for b in manifest['integrity']['short_close_bars']]
    registry={'version':'0.28','scope':'GAP_POLICY_DIAGNOSTIC_DEVELOPMENT_ONLY','final_evaluated':False,
              'source_sha256':manifest['normalized_sha256'],
              'engine_sha256':hashlib.sha256((ROOT/'research_gap.py').read_bytes()).hexdigest(),
              'start':data[0]['time'],'end_exclusive':end,'config':asdict(Config()),
              'attempts':[{'strategy':s,'status':'PENDING'} for s in STRATEGIES]}
    write(out/'registro.json',registry)
    summaries=[]
    for attempt in registry['attempts']:
        attempt['status']='RUNNING';write(out/'registro.json',registry)
        try:
            r=simulate(data,attempt['strategy'],101,len(data),partial_times=partial)
            write(out/(attempt['strategy']+'.json'),r)
            summaries.append({k:r[k] for k in ('name','status','incidents','open_quantity','eligible_for_approval')})
            attempt['status']='COMPLETED';attempt['diagnostic_status']=r['status']
        except Exception as exc:
            attempt['status']='FAILED';attempt['error']=str(exc)
        write(out/'registro.json',registry)
    write(out/'resumen.json',summaries)
    rows=''.join('<tr><td>'+html.escape(r['name'])+'</td><td>'+('Incompleta: posición sin resolver' if r['status']=='INCOMPLETE_OPEN_POSITION' else 'Diagnóstico terminado')+'</td><td>'+str(len(r['incidents']))+'</td></tr>' for r in summaries)
    page='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>MRFRESHlab · Interrupciones</title><style>body{background:#111827;color:#edf2f7;font:17px/1.6 system-ui;margin:0}main{max-width:950px;margin:auto;padding:25px}section{background:#1e293b;border-radius:14px;padding:24px;margin:20px 0}a{color:#8ddcff}td,th{padding:12px;text-align:left}table{width:100%}.scroll{overflow:auto}</style><main><a href="/">Oficina</a> · <a href="/historico">Histórico BTC</a><h1>Cómo tratamos las interrupciones</h1><p>MRFRESHlab v0.28 · Diagnóstico histórico</p><section><h2>Sin inventar precios</h2><p>Una interrupción con posición abierta detiene la prueba: el resultado queda incompleto, sin suponer una salida ni mostrar una rentabilidad final.</p><p>Si no hay posición, se bloquean entradas hasta disponer de 101 velas completas y consecutivas. Una vela parcial también reinicia esa espera.</p></section><section><h2>Comprobación sobre el periodo de desarrollo</h2><p>Septiembre de 2022 a agosto de 2024. Cuatro plantillas con parámetros fijos. No se ha abierto la evaluación final.</p><div class="scroll"><table><tr><th>Plantilla</th><th>Resultado del diagnóstico</th><th>Incidencias</th></tr>'''+rows+'''</table></div></section><section><h2>Alcance</h2><p>Estos resultados no aprueban estrategias. La hora ausente y el cierre anticipado permanecen en el registro. El nuevo diagnóstico está separado de las campañas anteriores; falta integrar esta política con sus criterios y con datos actuales.</p><p>Operación real deshabilitada.</p></section></main></html>'''
    (out/'informe.html').write_text(page,encoding='utf-8')
    return summaries

if __name__=='__main__':
    print(json.dumps(build(ROOT/'data/gap_diagnostic_v028'),ensure_ascii=False))
