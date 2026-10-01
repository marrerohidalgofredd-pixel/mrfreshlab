# v0.17 — Ciclo histórico PAPER

Nueva sesión persistente e independiente: histórico BTC → cinco reglas técnicas fijas → Council → Riesgo → compras/cierres simulados → memoria de resultados por operación. No son cinco agentes independientes ni una estrategia validada. Decisiones con la vela anterior cerrada, fills de la siguiente, costes, stop ATR, límite temporal, bloqueo de entradas y cierre en siguiente vela. Los gaps pueden superar el riesgo previsto. Exposición máxima 25%; presupuesto 0,5%, pérdida diaria 200 USDT y suelo 9000 sobre saldo inicial virtual 10000; no reglas de una firma.

Panel /ciclo accesible desde la oficina: avanzar 1/24/168 horas, resultados, posición, reglas y eventos. La animación 3D sigue siendo ilustrativa y las salas locales conservan su activación por informes locales; el replay no rellena departamentos sin datos. No se integró todavía una animación de cada evento ni aprendizaje automático. Experiencias en data/paper_cycle.db, separadas de la memoria colectiva y cuentas v0.15. No envía órdenes reales ni conecta Tradesyncer.

n8n: configuración Docker, lanzador y flujo manual de consulta preparados. NO instalado, NO probado dentro de n8n: red de descarga bloqueada y Docker ausente. Conectividad Docker→servidor loopback pendiente de comprobar. No se habilitó acceso público ni publicación de mensajes. Ver n8n/README.md.

Pruebas: 94 integración/laboratorio/ejecución/oficina/ciclo + 30 core (Python UTF-8). Once nuevas comprueban ausencia de datos futuros, reinicio/idempotencia, concurrencia, conciliación y costes, finalización, kill persistente y cierre, gap de stop, cambio de dataset, límites, rollback y API protegida. Navegador: avance, recarga, bloqueo, móvil y errores JS. No instalación en otro PC ni n8n probado.

Pendientes conservados: datos actuales, política validada research→votos, 10 acciones, aprendizaje/experiencia general, animación del ciclo en salas, conectores reales, reglas de firmas y vídeos del usuario. Cuando diga «ya estoy en casa», recordarle pasar los vídeos originales al PC y dar la ruta.
