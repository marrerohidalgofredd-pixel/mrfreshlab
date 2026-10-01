from pathlib import Path
import sys,json,shutil,hashlib
p=Path('Mrfresh_Trading_Floor_v0.14').resolve()
text='''# v0.14 — Laboratorio histórico terminado

29 de septiembre de 2026. Se retoma el research_lab.py interrumpido, sobre copia consistente de la instalación v0.13. Original del borrador conservado en CONTINUIDAD/borrador_v014.

Implementado: 4 estrategias (tendencia, ruptura, reversión, combinación 2/3), desarrollo 70% y evaluación 30% después del calentamiento; costes base/altos; stops, gaps, límite de pérdidas, exposición y duración; riesgo nominal incluye costes. Señal al cierre anterior, ejecución a apertura siguiente. Informe HTML con curvas, JSON y CSV accesibles desde la oficina y el servidor v0.14.

Datos: 8.712 velas BTCUSDT 1h, 363 días completos, 2025-09-01 a 2026-08-30 exclusivo. Fuente declarada Binance del archivo recuperado; no se descargó ni contrastó de nuevo. SHA-256 en informe. Datos reutilizados anteriormente, no evaluación virgen. Solo largos/efectivo. Sin señales enviadas al Council ni ejecución real.

Validación: 49 tests de integración/memoria/laboratorio/servidor (incluye 39 anteriores y 10 nuevos) + 30 tests core_v09 = 79. Navegador Edge: diez agentes, enlace al laboratorio, 16 filas, cuatro curvas, móvil 390px sin desbordamiento ni errores JS. Imagen revisada. ZIP generado por respaldo.py con CRC y SHA-256.

Pendientes conservados: datos actuales, 10 acciones, política research→votos, 500 días para patrones estacionales, cartera real, experiencia y animaciones. La v0.14 queda terminada dentro de su alcance de laboratorio histórico; no resuelve esos pendientes por inferencia. Próxima v0.15: Execution & Accounts y preparación Tradesyncer.
'''
(p/'CONTINUIDAD/PRUEBAS_v014.md').write_text(text,encoding='utf-8')
with (p/'CONTINUIDAD/ESTADO_PROYECTO.md').open('a',encoding='utf-8') as f:f.write('\n\n'+text)
progress=json.loads((p/'CONTINUIDAD/PROGRESO_ACTUAL.json').read_text())
progress.update(version='0.14',tests={'integration_memory_lab_server':49,'legacy_core':30},laboratory='completed: historical BTC, separate from Council')
progress['implemented'].append('historical laboratory and report, 16 comparisons')
(p/'CONTINUIDAD/PROGRESO_ACTUAL.json').write_text(json.dumps(progress,indent=2,ensure_ascii=False),encoding='utf-8')
(p/'LEEME_PRIMERO_v0.14.md').write_text('''# MRFRESH v0.14

Extrae todo el ZIP a una carpeta nueva y ejecuta ABRIR_MRFRESH_V014.bat. Requiere Python 3.10+. Hace respaldo, ejecuta pruebas, regenera el laboratorio y abre http://127.0.0.1:8765. Mantén la consola abierta. Si el puerto está ocupado, cierra la otra versión o ejecuta python -X utf8 server_v014.py --port 8766 --open.

En la oficina, pulsa Abrir laboratorio. Incluye informe histórico, operaciones CSV y JSON. También puedes abrir data/laboratorio/informe.html directamente; los enlaces de descarga requieren el servidor.

No sustituye tu v0.13; incluye copia consistente de sus datos y continuidad. EXPORTAR_PROGRESO.bat guarda un respaldo completo. PAPER_ONLY. Resultados del laboratorio separados de memoria, Council y cuentas reales.
''',encoding='utf-8')
sys.path.insert(0,str(p));from respaldo import snapshot,EXCLUDED
archive=snapshot(p,release=True)
out=Path('outputs');out.mkdir(exist_ok=True);dest=out/'Mrfresh_Trading_Floor_v0.14.zip';shutil.copy2(archive,dest)
print(dest,hashlib.sha256(dest.read_bytes()).hexdigest())
# Promote the finished release into the already-created next-version workspace.
target=Path('Mrfresh_Trading_Floor_v0.15')
for file in p.rglob('*'):
    rel=file.relative_to(p)
    if file.is_file() and not any(x in EXCLUDED for x in rel.parts):
        destination=target/rel;destination.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(file,destination)
shutil.copy2(dest,target/'CONTINUIDAD/versiones_originales'/dest.name)
