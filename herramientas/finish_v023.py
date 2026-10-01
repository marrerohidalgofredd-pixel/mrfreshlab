from pathlib import Path
import json,shutil
p=Path('Mrfresh_Trading_Floor_v0.23')
report='''# v0.23 — Simulador del presupuesto inicial

2026-09-30. Nueva pantalla /presupuesto, puerto 8791, ABRIR_MRFRESH_V023.bat. Componente aislado budget_preview.py: 50 EUR iniciales, pérdida total 5 EUR (10%), piso 45 EUR. Compra spot sin deuda con precios/costes expresados en EUR. No conectado a cuentas, cotizaciones, ledger ni ejecutor.

Recibe historial hipotético completo empezando en 50, equity neta de liquidación, efectivo, reserva de pérdida adicional de posiciones existentes, riesgo solicitado, entrada/stop, comisiones/deslizamiento por lado, mínimos, paso y límite de exposición. Campos obligatorios; no presupone costes ausentes iguales a cero. Usa Decimal y redondea cantidad hacia abajo. Dimensiona por el menor entre riesgo disponible y capital permitido, incluye comisiones de entrada/salida y deslizamiento. Rechaza cantidades que no alcanzan mínimos. Los beneficios no amplían el presupuesto de riesgo sobre 5 EUR. Pérdida neta respecto al capital inicial y reserva consumen ese presupuesto; no es suma bruta de todas las operaciones perdedoras.

Si cualquier punto de equity llega a 45 o menos, el escenario queda bloqueado aunque se recupere después. Esta memoria solo existe en el historial suministrado: no persiste entre escenarios independientes ni protege una cuenta real. Falta acordar con el usuario la contabilidad definitiva de pérdidas, límites diarios/por operación, exposición y tratamiento de posiciones abiertas. Stops y modelo no garantizan pérdida máxima por gaps, deslizamiento extraordinario o fallos.

Interfaz: valores de ejemplo identificados como ficticios (precio 100, stop 98, coste .001 por lado, riesgo .25 EUR). No son precios BTC actuales, tarifas de un proveedor ni límites de riesgo aprobados. El resultado CABE EN LA HIPÓTESIS solo comprueba aritmética y restricciones introducidas; no rentabilidad ni viabilidad real del capital. Nuevos escenarios no simulan una estrategia ni una cuenta de fondeo.

185 pruebas superadas: 155 tests/ y 30 core. Doce nuevas: costes/riesgo, umbral de pérdidas, bloqueo tras recuperación, ganancias sin ampliar presupuesto, reservas, saldo restante, mínimos de cantidad/notional, efectivo con comisión, números inválidos, coste ausente y rechazo de deuda/reinicio incompatible. Navegador Edge: cálculo, bloqueo por historial, mínimos, móvil sin desbordamiento, guardia de token y ausencia de errores JS. Capturas revisadas. Datos de usuario/estrategias existentes preservados; tests con bases temporales.

A-02 y F-02 avanzan pero siguen abiertos: falta proveedor y condiciones verificadas, límites completos, firma de fondeo y validación integrada. No nuevas casillas completas sin esos requisitos. PAPER_ONLY. La versión anterior permanece intacta; bases copiadas al crear entrega, sin sincronizar servidores viejos. Social sigue v0.21:8787 y n8n v0.17:8780. Consolidación de servicios pendiente.
'''
(p/'VERSION.json').write_text(json.dumps({'version':'0.23','name':'MRFRESHlab — Presupuesto simulado','mode':'PAPER_ONLY','released':'2026-09-30'}),encoding='utf-8')
(p/'CONTINUIDAD/PRUEBAS_v023.md').write_text(report,encoding='utf-8')
with (p/'CONTINUIDAD/ESTADO_PROYECTO.md').open('a',encoding='utf-8') as f:f.write('\n'+report)
progress=json.loads((p/'CONTINUIDAD/PROGRESO_ACTUAL.json').read_text(encoding='utf-8'));progress.update(version='0.23',tests={'integration':155,'legacy_core':30},next='Proveedor, límites y firma de fondeo para evaluar viabilidad real de 50 EUR; consolidar servicios')
progress['implemented'].append('isolated hypothetical 50 EUR sizing with costs, minimums, 5 EUR budget and history latch')
(p/'CONTINUIDAD/PROGRESO_ACTUAL.json').write_text(json.dumps(progress,ensure_ascii=False,indent=2),encoding='utf-8')
(p/'LEEME_PRIMERO_v0.23.md').write_text('# MRFRESHlab v0.23\n\nAbrir ABRIR_MRFRESH_V023.bat. Simulador http://127.0.0.1:8791/presupuesto.\n\nComprueba tamaños de compra spot con 50 EUR y presupuesto de pérdida 5 EUR, incluyendo costes, mínimos y riesgo reservado. Ejemplos ficticios y editables. No opera, no es una estrategia ni protección real persistente. Al alcanzar 45 EUR en el historial, no admite otra entrada en ese escenario aunque después se recupere.\n\n185 pruebas y navegador verificados. A-02/F-02 siguen parciales. Detalle en CONTINUIDAD/PRUEBAS_v023.md. Versiones anteriores conservadas; social sigue en 8787 y n8n en 8780, sin sincronización entre sus bases y esta entrega.\n',encoding='utf-8')
master=Path('PENDIENTES_PARA_OPERAR_EN_REAL.md');s=master.read_text(encoding='utf-8').replace('Base revisada: v0.22.','Base revisada: v0.23.')
lines=s.splitlines()
for i,line in enumerate(lines):
 if line.startswith('- [ ] F-02 '):lines[i]=line+' PARCIAL 2026-09-30 · v0.23: simulador aislado de tamaño/costes/mínimos, reserva y bloqueo en historial; evidencia CONTINUIDAD/PRUEBAS_v023.md (185 pruebas). No conectado al ejecutor ni tarifas reales, no prueba estrategia/fondeo; sigue abierto.'
s='\n'.join(lines)+'\n';s=s.replace('## Referencias internas','| 2026-09-30 | A-02/F-02 parciales | v0.23 simulador aislado 50 EUR/5 EUR con costes y mínimos; 185 pruebas y navegador. Sin órdenes ni verificación de proveedor. | Vídeos/firma, elegir proveedor, acordar límites restantes y consolidar servicios. |\n\n## Referencias internas');master.write_text(s,encoding='utf-8')
with Path('CONTEXTO_MRFRESHLAB.md').open('a',encoding='utf-8') as f:f.write('\n## v0.23 — presupuesto en simulación\nPantalla /presupuesto puerto8791. 50 EUR inicial, límite total 5 EUR, costes/mínimos/redondeo y riesgo reservado. Bloquea escenarios cuyo historial alcanza45 aunque recupere. No persiste entre escenarios ni enlaza cuentas/ejecutor; ejemplos ficticios, riesgo por operación sin acordar. 185 pruebas y navegador. A-02/F-02 parciales, no tachadas. Social8787/n8n8780 sin cambios, consolidación pendiente. Esperar vídeos/firma y proveedor para viabilidad real.\n')
for name in ('PENDIENTES_PARA_OPERAR_EN_REAL.md','CONTEXTO_MRFRESHLAB.md'):shutil.copy2(name,p/'CONTINUIDAD'/name)
shutil.copytree('estudios',p/'CONTINUIDAD/estudios',dirs_exist_ok=True)
for name in ('v023-presupuesto.png','v023-mobile.png'):shutil.copy2(name,p/'CONTINUIDAD'/name)
# Reuse the already-tested packaging/restore verification without re-running older release edits.
suffix=Path('finish_v022.py').read_text(encoding='utf-8').split('sys.path.insert(0,str(p.resolve()));from respaldo import snapshot',1)[1].replace('v0.22.zip','v0.23.zip')
import sys,hashlib,zipfile,tempfile,sqlite3
from contextlib import closing
sys.path.insert(0,str(p.resolve()));from respaldo import snapshot
exec(suffix)
