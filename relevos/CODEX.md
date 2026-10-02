# Relevo Codex — preparación del ciclo v0.40

Rama: codex/datos-v040. Trabajo previo: FinZon de lectura (v0.31) y borrador de conciliación (antes denominado v0.32). Se rescata como desarrollo, sin nueva entrega numerada.

Conciliación real: 2 propuestas y31 noticias nuevas;375 observaciones de procedencia; segunda pasada cero inserciones/cero procedencia nueva. Cuatro pruebas específicas correctas. Falta prueba general y cambio de lectores. n8n requiere iniciar sesión en el navegador disponible; no se han cambiado su flujo ni la automatización social.

FinZon: caché de5 respuestas, cuota de prueba agotada, sin depósitos. Trabajo de v0.31 pasó247 pruebas. No se ha aprobado cartera real.

Siguiente: mantener un checkout propio, integrar el borrador sin ZIP, validar contratos con Claude; finalizar conciliación de lectores y probar antes de retirar servidores legados.

Recarga: no necesaria para este cambio de reglas. Catálogo directo FinZon puede requerir reabrir tarea, pero no bloquea estos trabajos.

2026-10-02: checkout propio creado en desarrollo-codex. Commit7210262 preserva código FinZon y conciliación.251 pruebas correctas. Los cambios locales en data/news_context.db, data/research_desk.db y research_events.jsonl son datos intencionales preservados; NO restaurar para limpiar git ni publicar sin revisión. Caché FinZon, snapshots y evidencias extra locales también preservados. Lectores externos siguen en servicios legacy. Limpieza de Escritorio terminada:3 hitos,23ZIP retirados,501.187.426 bytes. No afirmar limpieza completa de Documents.

## 2026-10-02 — lectores unificados en desarrollo v0.40
- [x] OCT-01-N8N-LECTOR · Flujo existente migrado a8809, identidad exacta y PAPER_ONLY exigidos, ejecución positiva y rechazo con identidad incorrecta comprobados; restauración y reexportación final verificadas. Evidencia estudios/conciliacion-20261002/LECTORES_V040.json y producto/n8n/LECTOR_V040.md. Cinco pruebas de operación superadas.
- [x] OCT-01-SOCIAL-CONFIG · Destino de automatización actualizado a8809 con comprobación de identidad y research-inbox si falla; frecuencia6h conservada. Configuración leída de vuelta; ejecución programada posterior aún pendiente. Envío duplicado de propuesta existente devuelve mismoID sin nueva fila.

Conciliación adicional:20 titulares nuevos y198 observaciones de procedencia;2 propuestas y90 titulares visibles. Servicio desarrollo-codex/producto activo en8809, instance_id=d89d601a145524a4; development=true, destino0.40, base0.31. RSS público habilitado:CoinDesk25,CNBC30,Federal Reserve20 en última consulta correcta; no son cotizaciones ni señales aprobadas. Workers de experimentación apagados y órdenes reales deshabilitadas. Sin ZIP ni entrega nueva; main y rama Claude sin cambios de producto.

OCT-01 global sigue abierto: observar próxima ejecución social, conciliar diferencias finales al retirar servicios antiguos y probar restauración integrada. Versiones antiguas siguen abiertas y pueden recibir RSS; no declarar cierre completo ni borrar sus carpetas. Siguiente: retirada controlada con inventario final de procesos y bases, manteniendo datos originales. Recarga necesaria:no; servicio de desarrollo reiniciado por Codex y flujo n8n actualizado, sin cambiar OAuth.

## 2026-10-02 — retirada y recuperación local comprobadas
- [x] OCT-01-RETIRADA · Servicios legacy8780/8787/8803/8805/8807 detenidos después de pausar colas e inventariar procesos. Solo8809 permanece abierto para MRFRESHlab; n8n5678 conservado. Originales no borrados. Evidencia estudios/conciliacion-20261002/PROCESOS_RETIRADOS.json y CIERRE_RETIRADA.json.
- [x] OCT-01-CONCILIACION-FINAL · Comparación offline de v0.21/.29/.30/.31:0 propuestas nuevas,0 titulares nuevos,526 registros adicionales de procedencia;451 variantes conservadas sin sobrescribir. Repetición:0 inserciones y0 nueva procedencia. No importar saldos, órdenes ni aprobaciones. Evidencia RETIRADA_Y_CONCILIACION.json.
- [x] OCT-01-RECUPERACION-LOCAL · Estado data/configuración recuperado:129 archivos verificados por hash,11SQLite íntegras, servicio de prueba y APIs de investigación/ejecución/ciclo correctas,2propuestas y90titulares. Usa el código existente del checkout; no sustituye instalación limpia de la futura entrega v0.40. Evidencia RECUPERACION_LOCAL.json. Resguardo por contenido en resguardo-local,143objetos/32.364.013bytes. Sin ZIP intermedio. Copia temporal comprobacion-recuperacion-local conservada: revisión automática rechazó su eliminación recursiva, motivo bloqueado por política. No reintentar por otra vía.
- [x] OCT-01-SOCIAL-LECTOR · Avisos de automatización recibidos13:20/19:20UTC atendidos tras migración; identidad8809 verificada y búsqueda realizada sin nuevos candidatos verificables. TikTok bloqueado; no se vio/escuchó vídeo ni se añadieron propuestas. Evidencia research-inbox/revision_social_20261002_retirada.json. n8n ejecutado de nuevo correctamente después de retirar servicios.

Servicio vigente: desarrollo-codex/producto,8809, RSS habilitado, workers apagados, PAPER_ONLY. No reabrir servicios antiguos por defecto. Se conservan carpetas originales y datos únicos; la limpieza física adicional requiere inventario, no es necesaria para continuar. No nueva publicación ni cambios de producto en main/Claude.

OCT-01 cumple su bloque de consolidación local (inventario, identidad, copia/recuperación y lectores). S-04 global y P-02 de PAPER actual no se declaran terminados por este trabajo. Siguiente bloque: OCT-02, contrato/instrumento y captura pública BTC actual con caducidad y reconexión, sin órdenes reales. Recarga necesaria:no; el servicio correcto ya está reiniciado.

## 2026-10-02 — captura pública BTC, primer bloque OCT-02
- [x] OCT-02-CAPTURA-BASE · Desarrollo v0.40: lector manual btc_capture.py para BINANCE:SPOT:BTCUSDT:1m:UTC, fuente pública data-api.binance.vision sin claves ni órdenes. Primera lectura999velas cerradas; lectura posterior 1001velas acumuladas. Persistencia SQLite separada data/current_btc/observations.db, ID por apertura UTC, OHLCV decimal validado y hash, sin copiar datos a histórico ni cuentas. Evidencia estudios/captura-btc/PRUEBA_CAPTURA_20261002.json en rama Codex.
- [x] OCT-02-CAPTURA-PRUEBAS ·7pruebas:duplicado/reinicio/caducidad, corrección sin sobrescribir, huecos/NaN/OHLC inválido, vela abierta excluida, desconexión/reconexión con cursor persistente, desfase del reloj y recuperación incompleta. Nuevas lecturas manuales se reanudan desde última vela; no hay reintentos sin límite ni proceso automático.

Estado de observación recalculado al leer: FRESH/STALE/CATCHING_UP/BLOCKED/EMPTY; desajuste del reloj superior5s y datos inválidos bloquean la captura; caducidad90s. execution_eligible=false siempre. Instrumento elegido solo como fuente de investigación: no equivale a elegir bróker o autorizar cuenta BTCUSDT. Comisiones, mínimos y dimensionamiento operativo pendientes. Faltan archivo de respuestas originales, ficha completa, captura continua supervisada e integración del veto de datos con futuro PAPER actual. No afirmar D-01/D-05/D-06 ni OCT-02 completos.

Siguiente: ficha pública del instrumento y captura supervisada con límites de reintentos; contrato de lectura para Claude antes de conectar interfaz. Sin endpoint nuevo ni cambios en UI/Claude. Datos locales no subir a Git automáticamente. Sin ZIP nuevo. Recarga necesaria:no; lector independiente, servicio8809 sin cambios.

Propuesta de contrato (pendiente de acuerdo, sin API HTTP): snapshot incluye instrument, bars, last_open_time, received_at, server_time, status, mode=OBSERVATION_ONLY, live_orders_enabled=false y execution_eligible=false. Las fechas son milisegundos UTC, volumen en BTC y precios en USDT. Falta de campos se interpreta como no disponible. No usar esto como feed operativo todavía.

## 2026-10-02 — ficha pública y sesiones de captura BTC
- [x] OCT-02-FICHA-PUBLICA · exchangeInfo BTCUSDT spot consultado, identidad y filtros básicos validados, filtros originales conservados; unidades BTC/USDT y UTC explícitas. Comisiones/elegibilidad de cuenta desconocidas, ejecución deshabilitada. Evidencia desarrollo-codex/estudios/captura-btc/SUPERVISOR_20261002.json. No completa D-01 operativo.
- [x] OCT-02-SUPERVISOR · Captura por sesiones acotadas, exclusión entre procesos, máximo3fallos transitorios consecutivos, espera progresiva/Retry-After;403/418 e integridad paran. Respuestas originales con SHA256 y registro de URL/recepción, máximo100MB sin borrado automático.16pruebas correctas; sesión real2consultas y verificación final1consulta;1079velas acumuladas. Sesiones terminadas, no queda capturador indefinido ni tarea programada nueva.

OCT-02 sigue parcial: falta contrato/API con Claude, validación operativa de instrumento/costes y veto conectado a PAPER actual. Siguiente: exponer estado de captura de solo lectura con contrato acordado y comprobar desconexión/caducidad de extremo a extremo. Manual estudios/captura-btc/CAPTURA_SUPERVISADA.md en rama Codex. No nuevo ZIP ni cambios en UI. Recarga necesaria:no; no se ha modificado el servidor8809.

## 2026-10-03 — estado BTC conectado al servidor
- [x] OCT-02-API-LECTURA · GET/api/btc-capture y campo btc_capture en api/system/health, sin red ni crear bases al leer; resumen en/sistema. Lectura SQLite solo lectura, caducidad recalculada; ausencia EMPTY, almacenamiento dañado BLOCKED y cantidades desconocidas null. modeOBSERVATION_ONLY y execution_eligible=false siempre. Contrato contratos/BTC_CAPTURA_V040.md disponible en rama Codex; adopción por Claude pendiente.
- [x] OCT-02-API-PRUEBAS ·241pruebas tests/ correctas (20BTC incluidas,4HTTP):fresco→caducado, desconexión conservando datos, DB dañada y consulta vacía sin crear captura. En8809 real se comprobó STALE→FRESH tras nueva captura,1100velas. Evidencia estudios/captura-btc/API_BTC_20261003.json. Servicio reiniciado; RSS permanece habilitado, workers apagados y dinero real bloqueado.

Claude ha publicado bloque1 de panel de estado en origin/claude/interfaz-v040, commitfb6616b, con solicitud de servir/estado y sus archivos. Su relevo declara16pruebas en su entorno; Codex aún no ha revisado ni integrado esa UI. Archivos de Claude intactos. Siguiente: revisar su entrega y conectar rutas acordadas sin duplicar su trabajo; mantener validación operativa/costes y veto a PAPER actual pendientes. OCT-02 sigue parcial. Sin ZIP ni nueva entrega. Recarga necesaria:no; backend actualizado ya cargado. Recargar/sistema para ver el resumen.

## 2026-10-03 — rutas del panel y revisión cruzada (v0.40 en desarrollo)
- [x] COORD-UI-RUTAS · Codex preparó /estado y recursos explícitos con Host/no-store/nosniff; ausencia de UI devuelve 503. 245 pruebas backend correctas, 4 nuevas. Archivos exactos de Claude servidos por make_server en bases temporales y verificados por hash. Evidencia desarrollo-codex/estudios/revision-ui/VERIFICACION_20261003.json y REVISION_20261003.md.
- [x] COORD-UI-REVISION-INICIAL · PR #1 fb6616b revisado sin editar UI: 5 pruebas estáticas correctas; 11 de navegador omitidas (Playwright ausente). Dos correcciones solicitadas en relevo: bloqueo real mostrado como confirmado con system caducado y fallback FinZon que no se renueva. No aprobación ni fusión.
Siguiente: Claude corrige esos casos y añade pruebas; Codex revisa nuevo commit y verifica integración visual. OCT-02 sigue parcial (costes/validación operativa y veto PAPER pendientes). Servicio8809 no reiniciado; /estado aún no publicado en él. Sin ZIP. Recarga necesaria: no.
