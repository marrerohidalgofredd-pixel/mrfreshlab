from pathlib import Path
import json,shutil,sys,hashlib,zipfile,tempfile,sqlite3
from contextlib import closing
p=Path('Mrfresh_Trading_Floor_v0.22')
report='''# v0.22 — Evidencia reproducible por experimento

2026-09-30. V-01 terminado para las cuatro plantillas y variantes de la cola actual. Desde Experimentos, seleccionar una variante calculada y pulsar Descargar evidencia completa. El servidor recalcula sus cuatro escenarios con el código/datos correspondientes y exige igualdad de métricas guardadas. Motor, fuente, identidad o resultados incompatibles bloquean la exportación. No modifica resultados ni estados del catálogo.

ZIP autónomo: datos originales, código de simulación y cola, configuración, resultados completos, CSV de operaciones/curvas/señales, informe HTML, revisiones relacionadas y manifiesto SHA256. Ejecutar evidence_replay.py con Python 3.10+ después de extraer un paquete de confianza: comprueba integridad y reproduce operaciones, curvas y señales. No requiere la instalación, red, bróker o claves. Versiones de Python distintas pueden causar una diferencia: se informa como fallo. SHA256 respecto al manifiesto no acredita autenticidad ante un atacante que reescriba el paquete entero.

Señales por barra son entradas al simulador, no órdenes; las operaciones incluyen motivos de salida. Marcas intrabar no determinan el instante dentro de la vela. Las revisiones de catálogo/propuestas y robustez se conservan como instantáneas; la exportación no vuelve a decidir, ni recalcula opiniones humanas. Historial completo por ficha, sin el límite de 100 eventos de la UI. La instantánea de propuestas y la de catálogo se leen por separado y se identifican como tales, no una transacción conjunta entre bases. No incluye claves ni registros de cuentas; sí puede contener notas de revisión del proyecto.

No aplica el nuevo protocolo A-03: el motor histórico anterior permanece idéntico, incluida su identidad/hash. Datos reutilizados; no validación independiente, no PAPER actual ni habilitación real. El bootstrap y las ventanas de robustez no se reejecutan con el comando de reproducción de los cuatro escenarios; su informe se conserva si ya existe en la ficha relacionada. Las ideas nuevas y otros mercados siguen pendientes.

Verificación: 143 tests/ + 30 core = 173 pruebas superadas. Seis nuevas cubren pendientes/IDs inválidos, reproducción independiente e integridad sin mutación, fuente cambiada, métricas alteradas, motor incompatible e historial superior a 100 eventos. Edge: descarga ZIP desde UI, guardia de token, móvil sin desbordamiento y sin errores JS. ZIP descargado extraído a carpeta temporal: cuatro escenarios y 300 cierres reproducidos exactamente sobre el histórico completo (son operaciones sumadas entre escenarios, no 300 observaciones independientes). Pruebas sobre bases temporales. Corregida sincronización de botones durante acciones de cola para evitar clics ignorados mientras una pausa terminaba.

Puerto 8789, ABRIR_MRFRESH_V022.bat. Versiones anteriores preservadas. El servicio social de Codex sigue apuntando a v0.21:8787; n8n a v0.17:8780. Las bases de v0.22 son copia consistente del estado al crear la entrega; cambios posteriores en servidores anteriores no se sincronizan. Unificar servicios/automatizaciones es pendiente operativo, no se afirma migración continua. Copia de la lista maestra y estudios incluida en continuidad; fuente principal en la raíz del espacio de trabajo.

Siguiente: elección de instrumento/proveedor (A-01/A-04) y datos independientes (D-02/D-03), o implementación del protocolo de validación V-02. No reabrir A-03 ni V-01 por notas históricas anteriores.
'''
(p/'VERSION.json').write_text(json.dumps({'version':'0.22','name':'MRFRESHlab — Evidencia reproducible','mode':'PAPER_ONLY','released':'2026-09-30'}),encoding='utf-8')
(p/'CONTINUIDAD/PRUEBAS_v022.md').write_text(report,encoding='utf-8')
with (p/'CONTINUIDAD/ESTADO_PROYECTO.md').open('a',encoding='utf-8') as f:f.write('\n\n'+report)
progress=json.loads((p/'CONTINUIDAD/PROGRESO_ACTUAL.json').read_text(encoding='utf-8'))
progress.update(version='0.22',tests={'integration':143,'legacy_core':30},next='Instrumento/proveedor y datos independientes; implementar protocolo A-03 sin reusar su evaluación final')
progress['implemented'].append('self-contained verified experiment evidence ZIP and offline deterministic replay')
(p/'CONTINUIDAD/PROGRESO_ACTUAL.json').write_text(json.dumps(progress,ensure_ascii=False,indent=2),encoding='utf-8')
(p/'LEEME_PRIMERO_v0.22.md').write_text('# MRFRESHlab v0.22\n\nAbrir ABRIR_MRFRESH_V022.bat. Experimentos: http://127.0.0.1:8789/experimentos.\n\nSeleccionar una variante calculada y Descargar evidencia completa. Extraer ZIP, abrir informe.html. Para comprobarlo independientemente: python -X utf8 evidence_replay.py. Incluye datos y código, cuatro escenarios con operaciones/curvas/señales y revisiones existentes. No necesita red ni cuenta de trading.\n\n173 pruebas y descarga/reproducción verificadas. Limitaciones en CONTINUIDAD/PRUEBAS_v022.md. Real bloqueado. Social permanece en v0.21:8787 y n8n en v0.17:8780; bases de entregas separadas, sin sincronización posterior.\n',encoding='utf-8')
master=Path('PENDIENTES_PARA_OPERAR_EN_REAL.md');s=master.read_text(encoding='utf-8');lines=s.splitlines()
for i,line in enumerate(lines):
    if line.startswith('- [ ] V-01 '):lines[i]=line.replace('- [ ]','- [x]',1)+' Completado: 2026-09-30 · v0.22 · evidencia: `Mrfresh_Trading_Floor_v0.22/CONTINUIDAD/PRUEBAS_v022.md`; ZIP autónomo, seis pruebas nuevas y reproducción independiente de cuatro escenarios. Alcance: variantes del motor histórico actual; revisiones existentes conservadas, no recalculadas.'
s='\n'.join(lines)+'\n';s=s.replace('## Referencias internas','| 2026-09-30 | V-01 completado | v0.22: evidencia autónoma por variante, métricas contrastadas, reproducción offline y descarga verificada; 173 pruebas. | A-01/A-04 y D-02/D-03 o implementar V-02; no activar real. |\n\n## Referencias internas');master.write_text(s,encoding='utf-8')
with Path('CONTEXTO_MRFRESHLAB.md').open('a',encoding='utf-8') as f:f.write('\n## v0.22 — V-01 completado\nExportación autónoma por experimento: código/datos/configuración, operaciones/curvas/señales y revisiones; reproduce cuatro escenarios y contrasta métricas guardadas. 173 pruebas y ZIP descargado reproducido offline (300 cierres entre escenarios). Puerto8789. No aplica A-03 ni activa real. Social continúa en v21:8787 y n8n en v17:8780; bases copiadas al crear entrega, sin sincronización de cambios posteriores. Pendiente unificación de servicios, elección de instrumento/datos y V-02.\n')
for name in ('PENDIENTES_PARA_OPERAR_EN_REAL.md','CONTEXTO_MRFRESHLAB.md'):shutil.copy2(name,p/'CONTINUIDAD'/name)
shutil.copytree('estudios',p/'CONTINUIDAD/estudios',dirs_exist_ok=True)
for name in ('v022-evidencia.png','v022-mobile.png'):shutil.copy2(name,p/'CONTINUIDAD'/name)
sys.path.insert(0,str(p.resolve()));from respaldo import snapshot
archive=snapshot(p,release=True);dest=Path('outputs/Mrfresh_Trading_Floor_v0.22.zip');shutil.copy2(archive,dest)
with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None;prefix=p.name+'/';m=json.loads(z.read(prefix+'CONTINUIDAD/MANIFIESTO_RESPALDO.json'))
        for name,h in m['files'].items():assert hashlib.sha256(z.read(prefix+name)).hexdigest()==h
        for name in z.namelist():assert (Path(tmp)/name).resolve().is_relative_to(Path(tmp).resolve())
        z.extractall(tmp)
    for dbpath in (Path(tmp)/p.name).rglob('*.db'):
        with closing(sqlite3.connect(dbpath.resolve().as_uri()+'?mode=ro',uri=True)) as db:assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
sha=hashlib.sha256(dest.read_bytes()).hexdigest();dest.with_suffix('.zip.sha256').write_text(sha+'  '+dest.name+'\n');print('ZIP/hash/restore OK',len(m['files']),sha)
