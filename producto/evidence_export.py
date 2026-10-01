"""Read-only, self-contained evidence bundles; fail closed on reproduction mismatch."""
import csv,hashlib,html,io,json,platform,sqlite3,zipfile
from contextlib import closing
from datetime import datetime,timezone
from pathlib import Path
from evidence_replay import rebuild,encoded

ROOT=Path(__file__).resolve().parent

def table_csv(rows):
    out=io.StringIO(newline='')
    if rows:
        writer=csv.DictWriter(out,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    return out.getvalue().encode('utf-8-sig')

def export_bundle(queue,identity,catalog=None,desk=None):
    if not isinstance(identity,str) or len(identity)!=64 or any(c not in '0123456789abcdef' for c in identity):raise ValueError('Identificador inválido')
    job=next((j for j in queue.snapshot()['jobs'] if j['id']==identity),None)
    if not job or job['state']!='COMPLETED':raise ValueError('Solo se exportan experimentos calculados')
    code={name:(ROOT/name).read_bytes() for name in ('research_lab.py','experiment_queue.py','evidence_replay.py')}
    engine=hashlib.sha256(code['experiment_queue.py']+code['research_lab.py']).hexdigest()
    if engine!=job['config']['engine_hash'] or hashlib.sha256(queue.raw).hexdigest()!=job['config']['source_hash']:raise ValueError('Cambió el motor o la fuente; no se atribuirá evidencia nueva al experimento antiguo')
    if hashlib.sha256(encoded(job['config']).encode()).hexdigest()!=identity:raise ValueError('Identidad incompatible')
    runs=rebuild(job,queue.raw)
    # Full history, not the catalog UI's latest 100 events.
    decisions={'captured_at':datetime.now(timezone.utc).isoformat(),'catalog_items':[],'catalog_events':[],'research_proposals':[],'note':'Instantáneas de revisión; no votos ni operaciones nuevas. No se recalculan las decisiones humanas ni la robustez.'}
    if catalog:
        with closing(sqlite3.connect(catalog.path)) as db:
            db.execute('BEGIN')
            decisions['catalog_items']=[item for (raw,) in db.execute('SELECT payload FROM strategies') if (item:=json.loads(raw)).get('evidence',{}).get('job_id')==identity]
            ids={i['id'] for i in decisions['catalog_items']}
            decisions['catalog_events']=[dict(zip(('seq','strategy_id','at','state','reason'),row)) for row in db.execute('SELECT * FROM history ORDER BY seq') if row[1] in ids]
    if desk:decisions['research_proposals']=[p for p in desk.snapshot()['proposals'] if p.get('job_id')==identity]
    files={**code,'dataset.json':queue.raw,'job.json':encoded(job).encode(),'runs.json':encoded(runs).encode(),'decisions.json':encoded(decisions).encode()}
    for run in runs:
        prefix=run['scenario']+'_'+run['window']
        for field in ('trades','equity','signals'):files[prefix+'_'+field+'.csv']=table_csv(run[field])
    rows=''.join('<tr>'+''.join('<td>'+html.escape(str(value))+'</td>' for value in (r['window'],r['scenario'],r['closed_trades'],round(r['return_pct'],4),round(r['max_drawdown_close_pct'],4)))+'</tr>' for r in runs)
    files['informe.html']=('''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Evidencia MRFRESHlab</title><style>body{font:16px system-ui;max-width:1000px;margin:30px auto;padding:15px;background:#10202b;color:#e0eeed}td,th{padding:12px;border-bottom:1px solid #456}pre{white-space:pre-wrap;overflow-wrap:anywhere}a{color:#8edbc5}</style><h1>Experimento reproducido · PAPER histórico</h1><p>Identificador: '''+identity+'''</p><p>Cuatro escenarios recalculados y contrastados con sus métricas guardadas. Histórico reutilizado: no muestra independiente ni aprobación real. Este informe conserva el protocolo antiguo de la cola; no implementa A-03.</p><table><tr><th>Ventana</th><th>Costes</th><th>Cierres</th><th>Retorno %</th><th>Caída al cierre %</th></tr>'''+rows+'''</table><h2>Archivos</h2><p>runs.json contiene operaciones, curva y señales de cada barra. Los CSV separan cada escenario. decisions.json conserva revisiones existentes, sin crear ni reconstruir decisiones ausentes.</p><p>Las señales son entradas al simulador; una señal positiva no demuestra una orden. Los motivos de salida y operaciones ejecutadas están en trades. Los tiempos intrabar no identifican el instante exacto dentro de la vela.</p><h2>Reproducir</h2><p>Extraer este paquete de confianza y ejecutar Python 3.10+ con: python -X utf8 evidence_replay.py. No necesita internet, bróker, credenciales ni archivos de la instalación. Comprueba integridad y contrasta operaciones, curvas y señales. Un hash acredita integridad relativa al manifiesto, no autenticidad frente a cambios deliberados del paquete completo.</p><h2>Configuración</h2><pre>'''+html.escape(json.dumps(job['config'],ensure_ascii=False,indent=2))+'''</pre><h2>Revisiones registradas</h2><pre>'''+html.escape(json.dumps(decisions,ensure_ascii=False,indent=2))+'''</pre></html>''').encode()
    files['LEEME.txt']=('MRFRESHlab v0.22 — evidencia de investigación\nAbra informe.html. Extraiga todos los archivos juntos y ejecute python -X utf8 evidence_replay.py solo en paquetes de confianza. Python usado al exportar: '+platform.python_version()+'. Las diferencias entre entornos se comunican como fallo, no se toleran silenciosamente.\nSin red ni operaciones reales. Datos y código incluidos; el paquete puede contener notas de revisión del proyecto. No contiene credenciales ni registros de cuentas. No ejecuta A-03 ni valida rentabilidad.\n').encode()
    manifest={'format_version':1,'app_version':'0.22','python_version':platform.python_version(),'job_id':identity,'files':{name:hashlib.sha256(raw).hexdigest() for name,raw in files.items()}}
    files['manifest.json']=encoded(manifest).encode()
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as archive:
        for name,raw in files.items():archive.writestr(name,raw)
    return out.getvalue()
