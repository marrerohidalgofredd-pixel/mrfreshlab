from pathlib import Path
import json,shutil,sys,hashlib,zipfile,tempfile,sqlite3
from contextlib import closing
p=Path('Mrfresh_Trading_Floor_v0.19')
(p/'VERSION.json').write_text(json.dumps({'version':'0.19','name':'MRFRESHlab — Cola de experimentos','mode':'PAPER_ONLY','released':'2026-09-30'}),encoding='utf-8')
report='''# v0.19 — Cola y variantes acotadas

30 septiembre 2026. Cola SQLite de experimentos históricos y panel /experimentos. Lote determinista de 12 variantes: cuatro reglas heredadas × stop ATR 1.5/2/2.5. Cada variante produce cuatro simulaciones nuevas: desarrollo/evaluación y costes base/altos. Total 48 comparaciones por lote. No crea nuevas reglas de entrada ni usa IA generativa.

Crear lote no lo ejecuta; iniciar/reanudar activa un trabajador del servidor. Pausar detiene entre variantes. Cancelar deja terminales los pendientes y conserva calculados. Repetir Crear no recupera cancelados ni duplica variantes. Los errores se conservan como FAILED; no hay reintentos automáticos. Para otra configuración se requiere una versión explícita del generador.

Cada variante se calcula y guarda atómicamente. Un corte revierte esa variante, que queda pendiente para recalcular al reanudar; no se presenta como completada ni se contabiliza un intento no confirmado. Las peticiones concurrentes se serializan. El arranque pausa la cola. Mientras una variante se calcula, su fila conserva Pendiente hasta confirmar el resultado; la cabecera indica Cola en marcha. El control puede esperar a que termine la variante actual. Worker daemon unido al cierre del servidor; no servicio de Windows, ni actividad al cerrar la aplicación.

Se guardan configuración, hashes de datos y motor, estado, intentos confirmados, error y métricas de las cuatro ventanas/escenarios. No se exporta en esta versión el detalle operación a operación de los nuevos experimentos; sí se conserva la configuración necesaria para reproducirlo. Los resultados no se incorporan automáticamente al catálogo ni al ejecutor. Todas las variantes se muestran, incluidos resultados negativos. Histórico usado antes: no holdout virgen, sin garantía de rentabilidad.

147 pruebas: 117 tests/ y 30 core_v09. Once nuevas cubren deduplicación/límite, pausa/reinicio, cancelación, reproducibilidad, error conservado, concurrencia, pausa de arranque, fin de lote, cambio de fuente, rollback de interrupción y API protegida sin avanzar el replay. Navegador Edge: lote completo de 12/48, cuatro resultados por ficha, recarga persistente, deduplicación, móvil sin desbordamiento y sin errores JS. Capturas revisadas. Datos de pruebas temporales; las entregas anteriores se conservan.

Abrir ABRIR_MRFRESH_V019.bat; puerto 8783. La cola nueva se entrega vacía. n8n permanece fuera del paquete y su flujo original continúa apuntando a v0.17:8780. No se cambió la cuenta ni las credenciales de n8n.

Pendiente: robustez ampliada/Monte Carlo, promoción explícita de resultados al catálogo con evidencias completas, conexión controlada a ejecución, más datos y reglas generadoras, visualización del trabajador en la oficina. La oficina conserva los contextos de v0.18; la actividad de la cola se ve en el panel Experimentos. Vídeos originales de las dos miniaturas pendientes sin bloquear trabajo. PAPER_ONLY.
'''
(p/'CONTINUIDAD/PRUEBAS_v019.md').write_text(report,encoding='utf-8')
with (p/'CONTINUIDAD/ESTADO_PROYECTO.md').open('a',encoding='utf-8') as f:f.write('\n\n'+report)
progress=json.loads((p/'CONTINUIDAD/PROGRESO_ACTUAL.json').read_text(encoding='utf-8-sig'));progress.update(version='0.19',updated='2026-09-30',tests={'integration':117,'legacy_core':30},next='Robustez ampliada y promoción explícita de experimentos al catálogo; otros vídeos pendientes')
progress['implemented']+=['persistent bounded experiment queue','12 deterministic stop variants and 48 simulations','pause resume cancellation and atomic recovery']
(p/'CONTINUIDAD/PROGRESO_ACTUAL.json').write_text(json.dumps(progress,ensure_ascii=False,indent=2),encoding='utf-8')
(p/'LEEME_PRIMERO_v0.19.md').write_text('''# MRFRESHlab v0.19

Abrir ABRIR_MRFRESH_V019.bat (Python 3.10+). Panel: http://127.0.0.1:8783/experimentos.

1. Crear lote de 12 añade las variantes pendientes.
2. Iniciar / reanudar calcula cuatro escenarios por variante.
3. Ver ficha muestra resultados y configuración. Pausar y Cancelar pendientes actúan entre variantes. Cancelación definitiva del lote: no se restaura al pulsar Crear.
4. Al reiniciar, los resultados continúan guardados y la cola queda pausada.

La búsqueda está limitada a tres distancias de stop de cuatro reglas existentes. No construye estrategias arbitrarias ni opera. No hay promoción automática. Catálogo, ciclo PAPER y oficina siguen disponibles; las versiones anteriores se conservan. n8n no cambia su conexión previa.

Detalle de verificación y límites: CONTINUIDAD/PRUEBAS_v019.md. EXPORTAR_PROGRESO.bat crea respaldo verificado. La cola se entrega vacía; el lote mostrado en las capturas se ejecutó en una base temporal.
''',encoding='utf-8')
for name in ('v019-experimentos.png','v019-mobile.png'):shutil.copy2(name,p/'CONTINUIDAD'/name)
sys.path.insert(0,str(p.resolve()));from respaldo import snapshot
archive=snapshot(p,release=True);dest=Path('outputs/Mrfresh_Trading_Floor_v0.19.zip');shutil.copy2(archive,dest)
with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None;prefix=p.name+'/';m=json.loads(z.read(prefix+'CONTINUIDAD/MANIFIESTO_RESPALDO.json'))
        for name,h in m['files'].items():assert hashlib.sha256(z.read(prefix+name)).hexdigest()==h
        for name in z.namelist():assert (Path(tmp)/name).resolve().is_relative_to(Path(tmp).resolve())
        z.extractall(tmp)
    for dbpath in (Path(tmp)/p.name).rglob('*.db'):
        with closing(sqlite3.connect(dbpath.resolve().as_uri()+'?mode=ro',uri=True)) as db:assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
sha=hashlib.sha256(dest.read_bytes()).hexdigest();dest.with_suffix('.zip.sha256').write_text(sha+'  '+dest.name+'\n');print('ZIP/hash/restore OK',len(m['files']),sha)
with Path('CONTEXTO_MRFRESHLAB.md').open('a',encoding='utf-8') as f:f.write('\n## v0.19 terminada\nCola SQLite, lote acotado 12 variantes/48 simulaciones, pausa/reanudación/cancelación y resultados reproducibles. 147 pruebas y navegador. ZIP verificado outputs/Mrfresh_Trading_Floor_v0.19.zip. Puerto8783. No promoción automática ni órdenes; n8n sigue leyendo v17. Próximo: robustez y promoción explícita al catálogo.\n')
