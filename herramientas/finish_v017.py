from pathlib import Path
import json
p=Path('Mrfresh_Trading_Floor_v0.17')
workflow={'name':'MRFRESHlab — consultar ciclo PAPER','active':False,'nodes':[{'parameters':{},'id':'manual','name':'Consultar manualmente','type':'n8n-nodes-base.manualTrigger','typeVersion':1,'position':[0,0]},{'parameters':{'url':'http://host.docker.internal:8765/api/cycle','sendHeaders':True,'headerParameters':{'parameters':[{'name':'Host','value':'127.0.0.1:8765'}]},'options':{'timeout':10000}},'id':'status','name':'Estado historico PAPER','type':'n8n-nodes-base.httpRequest','typeVersion':4.2,'position':[280,0]}],'connections':{'Consultar manualmente':{'main':[[{'node':'Estado historico PAPER','type':'main','index':0}]]}},'settings':{'executionOrder':'v1'}}
(p/'n8n/supervision.json').write_text(json.dumps(workflow,ensure_ascii=False,indent=2),encoding='utf-8')
(p/'VERSION.json').write_text(json.dumps({'version':'0.17','name':'MRFRESHlab — Ciclo histórico PAPER','mode':'PAPER_ONLY','released':'2026-09-29'}),encoding='utf-8')
report='''# v0.17 — Ciclo histórico PAPER

Nueva sesión persistente e independiente: histórico BTC → cinco reglas técnicas fijas → Council → Riesgo → compras/cierres simulados → memoria de resultados por operación. No son cinco agentes independientes ni una estrategia validada. Decisiones con la vela anterior cerrada, fills de la siguiente, costes, stop ATR, límite temporal, bloqueo de entradas y cierre en siguiente vela. Los gaps pueden superar el riesgo previsto. Exposición máxima 25%; presupuesto 0,5%, pérdida diaria 200 USDT y suelo 9000 sobre saldo inicial virtual 10000; no reglas de una firma.

Panel /ciclo accesible desde la oficina: avanzar 1/24/168 horas, resultados, posición, reglas y eventos. La animación 3D sigue siendo ilustrativa y las salas locales conservan su activación por informes locales; el replay no rellena departamentos sin datos. No se integró todavía una animación de cada evento ni aprendizaje automático. Experiencias en data/paper_cycle.db, separadas de la memoria colectiva y cuentas v0.15. No envía órdenes reales ni conecta Tradesyncer.

n8n: configuración Docker, lanzador y flujo manual de consulta preparados. NO instalado, NO probado dentro de n8n: red de descarga bloqueada y Docker ausente. Conectividad Docker→servidor loopback pendiente de comprobar. No se habilitó acceso público ni publicación de mensajes. Ver n8n/README.md.

Pruebas: 94 integración/laboratorio/ejecución/oficina/ciclo + 30 core (Python UTF-8). Once nuevas comprueban ausencia de datos futuros, reinicio/idempotencia, concurrencia, conciliación y costes, finalización, kill persistente y cierre, gap de stop, cambio de dataset, límites, rollback y API protegida. Navegador: avance, recarga, bloqueo, móvil y errores JS. No instalación en otro PC ni n8n probado.

Pendientes conservados: datos actuales, política validada research→votos, 10 acciones, aprendizaje/experiencia general, animación del ciclo en salas, conectores reales, reglas de firmas y vídeos del usuario. Cuando diga «ya estoy en casa», recordarle pasar los vídeos originales al PC y dar la ruta.
'''
(p/'CONTINUIDAD/PRUEBAS_v017.md').write_text(report,encoding='utf-8')
with (p/'CONTINUIDAD/ESTADO_PROYECTO.md').open('a',encoding='utf-8') as f:f.write('\n\n'+report)
progress=json.loads((p/'CONTINUIDAD/PROGRESO_ACTUAL.json').read_text(encoding='utf-8'));progress.update(version='0.17',tests={'integration_memory_lab_execution_office_cycle':94,'legacy_core':30},n8n='Prepared only; installation blocked; Docker connectivity unverified',next='Finish n8n installation when network permits; animate replay events in office; videos on return home')
progress['implemented']+=['isolated historical PAPER pipeline','persistent per-trade experience','historical cycle control panel']
(p/'CONTINUIDAD/PROGRESO_ACTUAL.json').write_text(json.dumps(progress,ensure_ascii=False,indent=2),encoding='utf-8')
(p/'LEEME_PRIMERO_v0.17.md').write_text('''# MRFRESHlab v0.17

Abrir ABRIR_MRFRESH_V017.bat (Python 3.10+). En la oficina, pulsar Ciclo PAPER. Avanzar un día o semana para recorrer el histórico y ver operaciones y resultados. La sesión se guarda; cerrar la ventana no borra el progreso. Bloquear entradas cierra la posición al procesar la próxima vela.

El histórico no representa cotizaciones actuales. Saldo virtual separado de las cuentas del panel. No hay órdenes reales ni estrategia validada como rentable. Los resultados observados no actualizan automáticamente la política.

n8n todavía no instalado: consultar n8n/README.md. Se incluye la preparación de Docker y un flujo de consulta pendiente de prueba.

Las versiones anteriores y sus lanzadores se conservan. Usar el lanzador V017 para esta entrega. EXPORTAR_PROGRESO.bat guarda copia verificada. Ver CONTINUIDAD/PRUEBAS_v017.md para alcance y pendientes.
''',encoding='utf-8')
