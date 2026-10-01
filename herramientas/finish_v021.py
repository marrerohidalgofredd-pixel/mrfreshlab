from pathlib import Path
import json,shutil,sys,hashlib,zipfile,tempfile,sqlite3
from contextlib import closing
p=Path('Mrfresh_Trading_Floor_v0.21')
(p/'VERSION.json').write_text(json.dumps({'version':'0.21','name':'MRFRESHlab — Investigación y Estudio','mode':'PAPER_ONLY','released':'2026-09-30'}),encoding='utf-8')
report='''# v0.21 — Investigación y Estudio

30 septiembre 2026. Nueva sala 3D con dos puestos ilustrativos: investigación/noticias y revisión social. Once salas en total. Tres líneas de investigación elegidas por el usuario: criptomonedas, índices/futuros y acciones. Panel /investigacion, puerto 8787, ABRIR_MRFRESH_V021.bat. Versiones previas conservadas.

Noticias RSS públicas: CoinDesk, CNBC y Federal Reserve. Consulta inmediata y cada cinco minutos mientras el servidor esté funcionando. Estado, fecha de consulta y publicación visibles; fechas ausentes, futuras o mayores de 72 horas no son recientes. Clasificación léxica inglesa del titular, no medición de sentimiento de mercado, análisis del artículo ni señal de trading. Verificación externa: 75 titulares, tres fuentes correctas. Si falla la red se conserva el contexto y se muestra el fallo. No streaming garantizado.

Exploración social: automatización heartbeat de Codex activa cada seis horas, ID investigaci-n-social-mrfreshlab, asociada a esta tarea. Hasta cinco fuentes nuevas por recorrido en los tres mercados, sin duplicar URLs ni confundir snippets con vídeos examinados. No APIs sociales conectadas; la búsqueda pública inicial no produjo reels verificados y TikTok bloqueó acceso automatizado. No se sortea ese bloqueo. Los enlaces nuevos entran sin revisión. Si el servidor está apagado se guardan en research-inbox del espacio de trabajo. La automatización vive en Codex, no dentro del ZIP; requiere disponibilidad de la aplicación/equipo. No publica mensajes ni opera cuentas.

Flujo persistente: bandeja → fuente revisada + reglas implementadas + histórico del símbolo → una variante histórica PAPER → robustez v0.20 → incorporación al catálogo y evaluación → tres controles programados (datos/método, riesgo, evidencia) → revisión humana. No son tres agentes IA independientes. Propuestas sin revisar, reglas nuevas y mercados sin datos quedan separados y no se simulan con datos de otro símbolo. Las plantillas de prueba disponibles son tendencia, ruptura, reversión y combinación 2/3; BTCUSDT es el único histórico conectado. Las ideas de código requieren desarrollo posterior. El formulario de versión revisada conserva la propuesta anterior.

Pruebas PAPER significa backtest histórico de una plantilla y configuración; no ejecución con cotizaciones actuales ni despliegue de código procedente de reels. Conserva las limitaciones de v0.20: histórico reutilizado, controles exploratorios no validados como selección rentable, Monte Carlo diagnóstico. Pausa compartida con cola de experimentos; al reiniciar la cola queda pausada según diseño previo, pudiendo reactivarse con Activar flujo PAPER. La configuración automática permite arrancar al aceptar una nueva propuesta compatible. Trabajos cancelados no se reintentan automáticamente.

Si todos los controles pasan, se requiere decisión humana con motivo. Preparar expediente lo coloca en REAL_AREA_BLOCKED; no activa dinero real, no enlaza el ejecutor ni transfiere capital. Requisitos pendientes visibles: bróker/conciliación, capital e instrumentos/límites, validación independiente y PAPER con datos actuales, autorización concreta de activación. Un expediente no demuestra fiabilidad futura.

Validación: 137 pruebas de integración/unidad + 30 del core (167). Once nuevas cubren recorrido real, deduplicación, revisión obligatoria, datos de otros mercados, desarrollo pendiente, pausa, no saltar revisión, expediente real bloqueado, URLs, cancelación y fallos/fechas RSS. Edge: once salas, formulario, prueba automática de tendencia rechazada por evidencia, acción sin datos bloqueada, guardia de token, móvil sin desbordamiento y sin errores JavaScript. Capturas revisadas. Pruebas con bases temporales, sin sembrar propuestas ficticias en la oficina real. Tres fuentes RSS verificadas por red. Respaldo CRC/SHA256 y restauración SQLite verificados.

Pendiente: datos independientes para índices/futuros y acciones, conectores autorizados de vídeo/transcripción, desarrollo de estrategias nuevas que lleguen a la bandeja, análisis de contexto más profundo, PAPER con datos actuales y validación de activación real. El flujo n8n existente permanece separado y lee v0.17:8780; esta versión no ha cambiado sus credenciales ni su flujo. Los dos vídeos que eran miniaturas siguen pendientes sin bloquear trabajo.
'''
(p/'CONTINUIDAD/PRUEBAS_v021.md').write_text(report,encoding='utf-8')
with (p/'CONTINUIDAD/ESTADO_PROYECTO.md').open('a',encoding='utf-8') as f:f.write('\n\n'+report)
progress=json.loads((p/'CONTINUIDAD/PROGRESO_ACTUAL.json').read_text(encoding='utf-8-sig'))
progress.update(version='0.21',updated='2026-09-30',tests={'integration':137,'legacy_core':30},next='Datos de otros mercados, fuentes sociales revisadas y PAPER con datos actuales',social_automation={'id':'investigaci-n-social-mrfreshlab','interval_hours':6,'external_to_release':True})
progress['implemented']+=['research cubicle with two illustrative roles','three-market research intake','public RSS every five minutes while server runs','filtered automatic historical PAPER and rule committee','human-reviewed dossier with real execution blocked']
(p/'CONTINUIDAD/PROGRESO_ACTUAL.json').write_text(json.dumps(progress,ensure_ascii=False,indent=2),encoding='utf-8')
(p/'LEEME_PRIMERO_v0.21.md').write_text('''# MRFRESHlab v0.21

Abrir ABRIR_MRFRESH_V021.bat (Python 3.10+). Oficina http://127.0.0.1:8787/ e Investigación http://127.0.0.1:8787/investigacion.

El cubículo tiene dos roles: noticias/estrategias y contenido social. Tres mercados en la bandeja; por ahora solo BTCUSDT dispone de histórico para probar. Las fuentes y reglas deben revisarse antes de enviar a pruebas automáticas. Las ideas nuevas quedan pendientes de desarrollo y los símbolos sin datos no se sustituyen por BTC.

El circuito calcula pruebas históricas y robustez, registra la evidencia y aplica un comité por reglas. Si pasa, requiere revisión humana. Preparar un expediente no habilita operaciones reales. Noticias cada cinco minutos con el servidor en marcha; búsqueda social programada cada seis horas desde Codex, sujeta al acceso público disponible. No se considera visto un vídeo por su miniatura o título.

EXPORTAR_PROGRESO.bat conserva una copia verificada. Alcance, pruebas y pendientes en CONTINUIDAD/PRUEBAS_v021.md. La automatización social y n8n son externos a este ZIP.
''',encoding='utf-8')
for name in ('v021-oficina.png','v021-investigacion.png','v021-mobile.png'):shutil.copy2(name,p/'CONTINUIDAD'/name)
sys.path.insert(0,str(p.resolve()));from respaldo import snapshot
archive=snapshot(p,release=True);dest=Path('outputs/Mrfresh_Trading_Floor_v0.21.zip');shutil.copy2(archive,dest)
with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None;prefix=p.name+'/';m=json.loads(z.read(prefix+'CONTINUIDAD/MANIFIESTO_RESPALDO.json'))
        for name,h in m['files'].items():assert hashlib.sha256(z.read(prefix+name)).hexdigest()==h
        for name in z.namelist():assert (Path(tmp)/name).resolve().is_relative_to(Path(tmp).resolve())
        z.extractall(tmp)
    for dbpath in (Path(tmp)/p.name).rglob('*.db'):
        with closing(sqlite3.connect(dbpath.resolve().as_uri()+'?mode=ro',uri=True)) as db:assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
sha=hashlib.sha256(dest.read_bytes()).hexdigest();dest.with_suffix('.zip.sha256').write_text(sha+'  '+dest.name+'\n');print('ZIP/hash/restore OK',len(m['files']),sha)
with Path('CONTEXTO_MRFRESHLAB.md').open('a',encoding='utf-8') as f:f.write('\n## v0.21 terminada\nSala Investigación y Estudio, dos roles, tres mercados; RSS cada 5 minutos; búsqueda social heartbeat cada 6 horas (investigaci-n-social-mrfreshlab), acceso público limitado sin APIs sociales. Propuestas revisadas compatibles → backtest BTC → robustez → catálogo/comité por reglas → revisión humana → expediente real bloqueado. 167 pruebas + navegador y RSS, copia verificada. Puerto 8787. No propuestas ficticias en producción. Pendientes: otros datos, nuevas reglas, vídeos accesibles, PAPER con datos actuales y gate real. Detalles en CONTINUIDAD/PRUEBAS_v021.md.\n')
