from pathlib import Path
import json,shutil,sys,hashlib,zipfile,tempfile,sqlite3
from contextlib import closing
p=Path('Mrfresh_Trading_Floor_v0.18')
f=p/'server_v018.py';s=f.read_text(encoding='utf-8').replace("('ciclo.html','text/html')","('ciclo_v018.html','text/html')");f.write_text(s,encoding='utf-8')
h=(p/'ciclo.html').read_text(encoding='utf-8').replace('V0.17','V0.18').replace('n8n: flujo de consulta preparado; instalación y prueba pendientes por la restricción de descarga.','n8n está instalado por separado. El flujo existente consulta la v0.17 en el puerto 8780; esta entrega utiliza el puerto 8781.')
(p/'ciclo_v018.html').write_text(h,encoding='utf-8')
(p/'VERSION.json').write_text(json.dumps({'version':'0.18','name':'MRFRESHlab — Catálogo y oficina histórica','mode':'PAPER_ONLY','released':'2026-09-30'}),encoding='utf-8')
report='''# v0.18 — Catálogo y oficina histórica

30 de septiembre de 2026. Continuación basada en la revisión del vídeo disponible. Los otros dos archivos son miniaturas JPEG; sus vídeos originales siguen pendientes y no bloquean el trabajo.

Implementado: catálogo persistente de cuatro estrategias del laboratorio. Cada versión queda identificada por reglas, parámetros, métricas, dataset y huella del motor. La importación repetida no duplica fichas; evidencia nueva crea una versión nueva. Evaluación de evidencia existente, historial de motivos, revisión manual, pausa, reanudación y retirada. Concurrencia mediante revisión esperada y peticiones idempotentes. No genera nuevas estrategias ni recalcula experimentos.

Filtro exploratorio v1: en las dos evaluaciones (costes base y altos), al menos 20 cierres, retorno positivo, drawdown al cierre máximo 10% y ausencia de bloqueo de riesgo. No constituye validación de rentabilidad. Aprobación manual solo para seguimiento PAPER; no conecta estas cuatro reglas con el ejecutor del replay, que conserva su política independiente. La evidencia no es un holdout virgen: el histórico ya se usó antes.

Oficina: tres vistas diferenciadas (local, histórico PAPER, diseño). El histórico equipa salas según evidencia del catálogo/ciclo y presenta eventos guardados con selección de sala. No genera informes ficticios para ocupar los diez puestos; no cambia el estado local al seleccionar un evento. Los movimientos siguen siendo ilustrativos; no hay nueva animación coreografiada por operación. Un evento histórico no se presenta como ejecución actual. Experiencia muestra resultados, sin aprendizaje automático.

Validación: 106 tests en tests/ (94 heredados, 12 nuevos) y 30 core_v09, total 136. Nuevos: importación/reinicio, versiones, aprobación condicionada, retirada, idempotencia, conflicto de revisión/petición, concurrencia, rechazo atómico de datos inválidos, aprobación/pausa/reanudación, aislamiento visual y rutas protegidas sin alterar ciclo. Navegador Edge: cuatro fichas, evaluación, persistencia al recargar, eventos, cambio de contexto, móvil sin desbordamiento y sin errores JS. Capturas revisadas. Pruebas en bases temporales.

n8n 2.41.3 sigue en la carpeta hermana n8n-local, con cuenta configurada y flujo probado para v0.17:8780. No se instala de nuevo ni se incluyen claves/base privada en este ZIP. v0.18 usa 8781. Lanzador ABRIR_MRFRESH_V018.bat. Entregas anteriores conservadas y SQLite copiado mediante respaldo consistente.

Pendientes: cola de experimentos, generador acotado, robustez ampliada/Monte Carlo, conectar estrategia aprobada con ejecución bajo política explícita, animación de transiciones, datos actuales/multiactivo y conectores. No operaciones reales. El ZIP se verifica por CRC, SHA256 y restauración de bases.
'''
(p/'CONTINUIDAD/PRUEBAS_v018.md').write_text(report,encoding='utf-8')
with (p/'CONTINUIDAD/ESTADO_PROYECTO.md').open('a',encoding='utf-8') as f:f.write('\n\n'+report)
progress=json.loads((p/'CONTINUIDAD/PROGRESO_ACTUAL.json').read_text(encoding='utf-8-sig'));progress.update(version='0.18',updated='2026-09-30',tests={'integration':106,'legacy_core':30},next='Cola persistente, generación acotada y robustez; originales de dos vídeos pendientes')
progress['implemented']+=['immutable strategy catalog','auditable evidence evaluation states','historical office context and event selection']
(p/'CONTINUIDAD/PROGRESO_ACTUAL.json').write_text(json.dumps(progress,ensure_ascii=False,indent=2),encoding='utf-8')
(p/'LEEME_PRIMERO_v0.18.md').write_text('''# MRFRESHlab v0.18

Abrir ABRIR_MRFRESH_V018.bat (Python 3.10+). Oficina: http://127.0.0.1:8781. Estrategias: /estrategias.

1. Abre una ficha y revisa sus cuatro resultados y limitaciones.
2. Escribe un motivo y pulsa Evaluar evidencia. Se guarda el resultado del filtro; no se lanza un backtest nuevo.
3. Solo las fichas que superen el filtro permiten aprobar seguimiento PAPER. Esa aprobación no abre operaciones ni sustituye la política del ciclo.
4. Desde Ciclo PAPER puedes avanzar el histórico. Vuelve a la oficina y selecciona Histórico PAPER para ver las salas vinculadas a sus registros. Pulsa un evento para seleccionar su sala.

La vista local y la previsualización de diseño siguen separadas. Los diez departamentos esperan sus datos propios. n8n continúa instalado por separado y su flujo original consulta la versión anterior en 8780.

Consulta CONTINUIDAD/PRUEBAS_v018.md. EXPORTAR_PROGRESO.bat genera respaldo verificado. Las versiones anteriores y los originales del Escritorio se conservan.
''',encoding='utf-8')
for name in ('v018-catalogo.png','v018-oficina.png','v018-mobile.png'):shutil.copy2(name,p/'CONTINUIDAD'/name)
sys.path.insert(0,str(p.resolve()));from respaldo import snapshot
archive=snapshot(p,release=True);dest=Path('outputs/Mrfresh_Trading_Floor_v0.18.zip');shutil.copy2(archive,dest)
with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None;prefix=p.name+'/';m=json.loads(z.read(prefix+'CONTINUIDAD/MANIFIESTO_RESPALDO.json'))
        for name,h in m['files'].items():assert hashlib.sha256(z.read(prefix+name)).hexdigest()==h
        for name in z.namelist():assert (Path(tmp)/name).resolve().is_relative_to(Path(tmp).resolve())
        z.extractall(tmp)
    for dbpath in (Path(tmp)/p.name).rglob('*.db'):
        with closing(sqlite3.connect(dbpath.resolve().as_uri()+'?mode=ro',uri=True)) as db:assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
sha=hashlib.sha256(dest.read_bytes()).hexdigest();dest.with_suffix('.zip.sha256').write_text(sha+'  '+dest.name+'\n');print('ZIP + hashes + restored SQLite OK',len(m['files']),sha)
with Path('CONTEXTO_MRFRESHLAB.md').open('a',encoding='utf-8') as f:f.write('\n## v0.18 terminada — 30 septiembre\nCatálogo de estrategias, evaluación de evidencia, estados e historial persistentes. Oficina con contexto histórico PAPER separado y selección de salas por eventos. 136 tests y navegador comprobados. outputs/Mrfresh_Trading_Floor_v0.18.zip verificado. Puerto8781. n8n permanece conectado a v17:8780. Próximo: cola y generación acotada/robustez. Otros dos vídeos son miniaturas y siguen pendientes sin bloquear trabajo.\n')
