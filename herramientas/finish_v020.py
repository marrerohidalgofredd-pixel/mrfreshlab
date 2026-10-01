from pathlib import Path
import json,shutil,sys,hashlib,zipfile,tempfile,sqlite3
from contextlib import closing
p=Path('Mrfresh_Trading_Floor_v0.20')
h=(p/'estrategias.html').read_text(encoding='utf-8').replace('V0.18','V0.20').replace('Cuatro estrategias del laboratorio, con versiones, pruebas y decisiones guardadas.','Estrategias del laboratorio y variantes incorporadas, con versiones, pruebas y decisiones guardadas.')
(p/'estrategias_v020.html').write_text(h,encoding='utf-8')
s=(p/'server_v020.py').read_text(encoding='utf-8').replace("('estrategias.html'","('estrategias_v020.html'")
(p/'server_v020.py').write_text(s,encoding='utf-8')
(p/'VERSION.json').write_text(json.dumps({'version':'0.20','name':'MRFRESHlab — Robustez y revisión','mode':'PAPER_ONLY','released':'2026-09-30'}),encoding='utf-8')
report='''# v0.20 — Robustez y candidatos revisados

30 septiembre 2026. Informe persistente por variante completada: tres subventanas contiguas del tramo de evaluación, escenario adverso con comisión 0,20% y deslizamiento 0,25% por lado y 200 remuestreos Monte Carlo con semilla derivada del ID del experimento. Se conservan hashes de datos, motor y protocolo, configuración, métricas y limitaciones.

Las tres ventanas reinician saldo y posición y liquidan al final: son sensibilidad temporal, no walk-forward con optimización. El histórico ya se utilizó anteriormente; no holdout virgen. Monte Carlo remuestrea con reemplazo PnL netos fijos sobre 10000 USDT, sin recomponer precios/fills/capitalización ni preservar dependencia temporal. Se muestran percentiles diagnósticos, no probabilidades de éxito. Sin operaciones, Monte Carlo queda insuficiente. No participa en aprobación automática.

Controles exploratorios adicionales: 2/3 ventanas con retorno positivo, al menos 5 cierres por ventana, caída máxima ≤10% y sin bloqueo en todas, retorno positivo bajo costes adversos sin bloqueo. Estos umbrales no están validados como selección rentable. Se suman a los 8 controles anteriores cuando una ficha proviene de estos experimentos. Las cuatro fichas históricas originales mantienen su política previa.

Flujo explícito: completar variante → calcular robustez → revisar informe → escribir motivo → incorporar CANDIDATA al catálogo → evaluar. Puede incorporarse una variante con controles fallidos para conservar/revisar evidencia; esa incorporación no equivale a aprobación. La evaluación muestra todos los fallos y bloquea aprobación si alguno falla. Duplicados conservan la ficha y su estado actual. No se cambian órdenes, política del replay ni cuentas. Fuente/motor cambiados bloquean la incorporación. Informes de protocolos previos se conservan en la base, pero solo el protocolo actual se usa para nuevas incorporaciones.

156 pruebas: 126 tests/ y 30 core. Nueve nuevas: bloqueo de variante pendiente, informe determinista/cache, ventanas contiguas, informe y motivo obligatorios, procedencia/deduplicación, evaluación sin saltar robustez, cambio de fuente, semilla/ausencia de operaciones y caso Monte Carlo constante conocido. Edge: lote, informe, incorporación, repetición sin duplicados, 12 controles en catálogo, móvil sin desbordamiento y sin errores JS. Capturas revisadas. Bases temporales para pruebas.

Puerto 8785, lanzador ABRIR_MRFRESH_V020.bat. Versiones anteriores conservadas. n8n continúa como instalación separada con flujo original a v0.17:8780; esta entrega no cambia sus credenciales ni ese flujo. Copia ZIP verificada con CRC/SHA256 y restauración SQLite.

Pendientes: más datos independientes; Monte Carlo por bloques u otros modelos de estrés; detalle de operaciones exportable por experimento; promoción controlada de una estrategia al ejecutor PAPER; visualización de la cola en la oficina. No trading real. Los dos vídeos originales que ahora solo son miniaturas siguen pendientes sin bloquear trabajo.
'''
(p/'CONTINUIDAD/PRUEBAS_v020.md').write_text(report,encoding='utf-8')
with (p/'CONTINUIDAD/ESTADO_PROYECTO.md').open('a',encoding='utf-8') as f:f.write('\n\n'+report)
progress=json.loads((p/'CONTINUIDAD/PROGRESO_ACTUAL.json').read_text(encoding='utf-8-sig'));progress.update(version='0.20',updated='2026-09-30',tests={'integration':126,'legacy_core':30},next='Evidencia exportable y conexión controlada de estrategia aprobada con ejecutor PAPER; más datos independientes')
progress['implemented']+=['three temporal robustness windows','adverse transaction cost scenario','seeded 200-sample PnL bootstrap','explicit reviewed experiment-to-catalog import','catalog checks include robustness failures']
(p/'CONTINUIDAD/PROGRESO_ACTUAL.json').write_text(json.dumps(progress,ensure_ascii=False,indent=2),encoding='utf-8')
(p/'LEEME_PRIMERO_v0.20.md').write_text('''# MRFRESHlab v0.20

Abrir ABRIR_MRFRESH_V020.bat (Python 3.10+). Panel http://127.0.0.1:8785/experimentos.

1. Crear lote e iniciar. Abrir la ficha de una variante calculada.
2. Calcular robustez y revisar ventanas, costes adversos y diagnóstico Monte Carlo.
3. Escribir un motivo y pulsar Incorporar como candidata.
4. Abrir Catálogo, seleccionar la nueva ficha y evaluar. Los controles de robustez también cuentan y los fallos impiden aprobar seguimiento PAPER.

Incorporar permite documentar tanto resultados buenos como malos; no activa operaciones. El Monte Carlo es un diagnóstico con supuestos limitados. Se conservan versiones anteriores y datos. EXPORTAR_PROGRESO.bat genera respaldo. Alcance y verificación en CONTINUIDAD/PRUEBAS_v020.md.
''',encoding='utf-8')
for name in ('v020-robustez.png','v020-mobile.png'):shutil.copy2(name,p/'CONTINUIDAD'/name)
sys.path.insert(0,str(p.resolve()));from respaldo import snapshot
archive=snapshot(p,release=True);dest=Path('outputs/Mrfresh_Trading_Floor_v0.20.zip');shutil.copy2(archive,dest)
with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None;prefix=p.name+'/';m=json.loads(z.read(prefix+'CONTINUIDAD/MANIFIESTO_RESPALDO.json'))
        for name,h in m['files'].items():assert hashlib.sha256(z.read(prefix+name)).hexdigest()==h
        for name in z.namelist():assert (Path(tmp)/name).resolve().is_relative_to(Path(tmp).resolve())
        z.extractall(tmp)
    for dbpath in (Path(tmp)/p.name).rglob('*.db'):
        with closing(sqlite3.connect(dbpath.resolve().as_uri()+'?mode=ro',uri=True)) as db:assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
sha=hashlib.sha256(dest.read_bytes()).hexdigest();dest.with_suffix('.zip.sha256').write_text(sha+'  '+dest.name+'\n');print('ZIP/hash/restore OK',len(m['files']),sha)
with Path('CONTEXTO_MRFRESHLAB.md').open('a',encoding='utf-8') as f:f.write('\n## v0.20 terminada\nRobustez: 3 ventanas, costes adversos, bootstrap diagnóstico 200 muestras; incorporación explícita al catálogo como candidata con motivo y sin duplicados. Controles adicionales bloquean aprobación ante fallos. 156 pruebas y navegador, ZIP verificado. Puerto8785. Pendiente evidencia exportable y conexión controlada a ejecución PAPER; datos independientes. n8n sin cambios.\n')
