from pathlib import Path
import json,shutil,sys,hashlib,zipfile,tempfile,sqlite3
from contextlib import closing
p=Path('Mrfresh_Trading_Floor_v0.24')
report='''# v0.24 — Límite individual del 1 %

2026-09-30. El simulador de presupuesto aplica en servidor min(riesgo solicitado, 1% de min(50 EUR, equity actual), presupuesto total restante después de pérdidas/reservas). El coste y deslizamiento modelados de ambos lados están incluidos en el riesgo. Nunca redondea hacia arriba para mínimos. Ganancias no elevan el techo de 0,50 EUR; pérdidas lo reducen (47 EUR → 0,47 EUR). Esta elección conservadora para la base del porcentaje se comunica explícitamente y no autoriza aumentar riesgo en el futuro. El tope agregado permanece 5 EUR y se conserva bloqueo al tocar 45 en el historial.

La UI muestra el límite individual y si recortó la solicitud. Ejemplos de precios/costes siguen siendo ficticios. Solo compra spot simulada en EUR, sin deuda ni cuenta conectada. No se ha instalado un control real persistente: cada escenario usa el historial proporcionado. Stops/modelo no garantizan una pérdida máxima real. No implementa límites diarios/semanales ni prueba rentabilidad.

190 pruebas: 160 tests/ + 30 core. Cinco nuevas prueban solicitud excesiva, capital reducido, ganancias sin ampliación, presupuesto agregado prioritario y solicitud menor respetada. Edge comprueba solicitud de 5 EUR reducida al límite 0,50, bloqueo por pérdidas, mínimos, token, móvil y ausencia de errores JS. Versiones anteriores preservadas. ZIP verificado con CRC/SHA256 y restauración SQLite.

Puerto8793, ABRIR_MRFRESH_V024.bat. Social permanece v21:8787 y n8n v17:8780; bases de nuevas versiones se copian al crear entrega y no sincronizan cambios posteriores de otros servidores. A-02/F-02 siguen parciales: faltan condiciones reales del proveedor, límites restantes, integración y firma de fondeo. Solo se completa la subtarea de imponer el 1% en el simulador.
'''
(p/'VERSION.json').write_text(json.dumps({'version':'0.24','name':'MRFRESHlab — Límite individual 1%','mode':'PAPER_ONLY','released':'2026-09-30'}),encoding='utf-8')
(p/'CONTINUIDAD/PRUEBAS_v024.md').write_text(report,encoding='utf-8')
with (p/'CONTINUIDAD/ESTADO_PROYECTO.md').open('a',encoding='utf-8') as f:f.write('\n'+report)
progress=json.loads((p/'CONTINUIDAD/PROGRESO_ACTUAL.json').read_text(encoding='utf-8'));progress.update(version='0.24',tests={'integration':160,'legacy_core':30});progress['implemented'].append('server enforced one percent hypothetical risk cap with conservative capital basis')
(p/'CONTINUIDAD/PROGRESO_ACTUAL.json').write_text(json.dumps(progress,ensure_ascii=False,indent=2),encoding='utf-8')
(p/'LEEME_PRIMERO_v0.24.md').write_text('# v0.24\n\nAbrir ABRIR_MRFRESH_V024.bat; http://127.0.0.1:8793/presupuesto. El servidor limita el riesgo simulado al 1% del menor entre capital inicial y actual, con techo inicial 0,50 EUR y límite total 5 EUR. Incluye costes modelados; no garantiza pérdidas reales. No hay cuenta conectada. Detalle y 190 pruebas: CONTINUIDAD/PRUEBAS_v024.md.\n',encoding='utf-8')
m=Path('PENDIENTES_PARA_OPERAR_EN_REAL.md');s=m.read_text(encoding='utf-8').replace('Base revisada: v0.23.','Base revisada: v0.24.').replace('registrado, todavía no impuesto automáticamente en v0.23.','impuesto en simulador v0.24 con base conservadora min(capital inicial, actual); no conectado a ejecución real.')
s=s.replace('## Referencias internas','| 2026-09-30 | A-02/F-02 parciales, subtarea 1% implementada | v0.24 impone límite individual con costes, sin superar 0,50 EUR y decreciente con capital; 190 pruebas y navegador. No cierra todos los controles pendientes. | Proveedor/fondeo, restantes límites e integración; consolidación de servicios. |\n\n## Referencias internas');m.write_text(s,encoding='utf-8')
with Path('CONTEXTO_MRFRESHLAB.md').open('a',encoding='utf-8') as f:f.write('\n## v0.24 — límite 1% aplicado en simulador\nPuerto8793. min(solicitado,1% de min(50,equity),riesgo agregado restante), costes incluidos. Techo0,50 EUR, baja con pérdidas; no sube con ganancias.190 pruebas+navegador. A-02/F-02 aún parciales, sin cuenta real, bloqueo solo por historial suministrado. Social8787/n8n8780, consolidación pendiente.\n')
for name in ('PENDIENTES_PARA_OPERAR_EN_REAL.md','CONTEXTO_MRFRESHLAB.md'):shutil.copy2(name,p/'CONTINUIDAD'/name)
for name in ('v024-presupuesto.png','v024-mobile.png'):shutil.copy2(name,p/'CONTINUIDAD'/name)
sys.path.insert(0,str(p.resolve()));from respaldo import snapshot
suffix=Path('finish_v022.py').read_text(encoding='utf-8').split('sys.path.insert(0,str(p.resolve()));from respaldo import snapshot',1)[1].replace('v0.22.zip','v0.24.zip');exec(suffix)
