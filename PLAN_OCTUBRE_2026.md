# MRFRESHlab — plan de octubre de 2026

> Cambio de alcance2026-10-04: prioridad vigente en PLAN_INCUBADORA_5_ANOS.md; índices vuelven al trabajo activo junto a oro/BTC. Protocolo nuevo60 meses (36/12/12). Calendario y estimaciones anteriores son históricos y requieren reestimación, no compromisos vigentes.

Revisión 2 · 2026-10-01T18:00:30+02:00 · Meta: 31/10/2026. Fechas objetivo condicionadas a sesiones disponibles, cuotas, datos y decisiones; no ejecución autónoma programada ni garantía de entrega.

## Resultado de octubre

Entregar una versión Windows integrada que capture datos actuales, ejecute PAPER técnico, conserve memoria y evidencias, imponga riesgo, muestre estado real y pueda restaurarse. BTC es la primera línea de integración por prioridad ya expresada; oro conserva sus estudios y avanza en datos/validación. Elegir BTC para ingeniería no selecciona un bróker ni autoriza inversión.

El ecosistema completo multiactivo, multi-cuenta y autónomo excede este alcance. Lo aplazado permanece en la lista maestra. Preferimos una cadena verificable de principio a fin a más pantallas desconectadas.

## Situación y límite de la fecha

Base v0.29: 236 pruebas documentadas, no repetidas al planificar. Último estudio: oro-piloto-5, septiembre–noviembre 2022; 1.487 filas BID y ASK por cara y siete ausencias pendientes de explicación. Servicios documentados: v0.29:8803, investigación v0.21:8787 y n8n:5678 leyendo v0.17:8780; disponibilidad actual aún por comprobar. La copia preparada para OpenCode no recibió avances del usuario: se retoma la carpeta original, no dos ramas activas.

El protocolo congelado A-03 exige 48 meses utilizables, desarrollo/validación/final independientes, mínimos de operaciones y revisión antes de PAPER calificable. Después exige **90 días naturales y 30 operaciones cerradas**, lo que tarde más, antes de considerar real. Octubre no alcanza esos 90 días aunque se iniciara hoy. La captura y PAPER de ingeniería tempranos no se contabilizan retroactivamente como validación de una estrategia aún no aprobada.

Por tanto, generar ingresos de trading antes del 31/10 no es un compromiso viable con el protocolo actual. No cambiaremos los filtros para perseguir esa fecha. La meta económica queda condicionada a evidencia y viabilidad; tampoco se presupone que 50 EUR puedan financiar la integración/proveedor elegido. No se autorizan pagos ni órdenes.

## Calendario y presupuesto de contexto

| Bloque | Objetivo de fechas | Entrega | Estimación de tokens |
|---|---|---|---|
| OCT-01 | 1–3 oct | Consolidar la base y el arranque | 6–10 mil |
| OCT-02 | 3–6 oct | Contratos, instrumento y captura actual | 10–18 mil |
| OCT-03 | 6–10 oct | PAPER técnico con datos actuales | 12–20 mil |
| OCT-04 | 10–16 oct | Datos independientes y evaluación completa | 16–28 mil |
| OCT-05 | 16–20 oct | Fallos, riesgo y recuperación | 12–22 mil |
| OCT-06 | 20–24 oct | Supervisión y oficina fiel al estado | 10–18 mil |
| OCT-07 | 24–27 oct | Candidata de entrega y expediente | 8–14 mil |
| OCT-08 | 28–31 oct | Reserva de correcciones y entrega | 6–10 mil |

Estimación total inicial: **80–140 mil**, más **25% de reserva: 100–175 mil tokens**. Son cifras de planificación de baja confianza, no tokens ya gastados, límites garantizados ni conversión del plan Plus. Incluyen lectura focalizada, razonamiento, cambios y verificación; herramientas y relecturas pueden elevarlas. Reestimar tras OCT-02 y ante un cambio de alcance. El tiempo natural de observación no se acorta usando más tokens.

Cuota observada al planificar: **97% restante en cinco horas; 84% semanal; 0 créditos extra**. Compartida con otras tareas y variable. La herramienta no da un contador exacto de tokens de este proyecto: registrar `null/no disponible` cuando no exista medición. Nunca deducir tokens a partir de porcentajes. Conservar porcentajes, hora de consulta y reinicio en próximas mediciones si se necesitan.

## Aceptación por bloque

### OCT-01 · Consolidar la base y el arranque

Dependencias: ninguna. Lista maestra: S-01, S-04, P-02.

Aceptación: Un lanzador identifica versión y origen de datos; inventario de puertos/bases, copia consistente y restauración probada. Mantener servicios anteriores hasta verificar migración.

### OCT-02 · Contratos, instrumento y captura actual

Dependencias: OCT-01. Lista maestra: A-01, D-01, D-04, D-05, D-06.

Aceptación: Ficha BTC para investigación, reloj y eventos tipados; captura pública reproducible, deduplicación, reconexión y veto por datos caducados. Costes desconocidos quedan explícitos, sin declarar viabilidad real.

### OCT-03 · PAPER técnico con datos actuales

Dependencias: OCT-02. Lista maestra: P-01, P-02, P-03, V-07, E-04, E-05.

Aceptación: Recorrido datos→regla versionada→Council→riesgo→simulación→memoria. Persistencia y límites conectados. Solo diagnóstico técnico si no hay estrategia aprobada; no cuenta para P-04.

### OCT-04 · Datos independientes y evaluación completa

Dependencias: OCT-02. Lista maestra: D-03, V-02, V-03, V-04, V-06, ORO-02.

Aceptación: Inventario de uso previo y protocolo A-03 aplicado. Continuar oro desde piloto 5 sin tocar final reservado hasta cumplir requisitos. Dictamen reproducible: insuficiente/rechazada/lista para revisión PAPER. No forzar aprobación.

### OCT-05 · Fallos, riesgo y recuperación

Dependencias: OCT-03. Lista maestra: P-05, V-08, E-03, E-04, E-05, S-04, S-06.

Aceptación: Pruebas de duplicados, reinicio, feed caído, orden simulada incierta, recuperación y límites; ninguna exposición duplicada. Adaptador de prueba real solo si proveedor/cuenta están definidos; no bloquear pruebas internas por eso.

### OCT-06 · Supervisión y oficina fiel al estado

Dependencias: OCT-03, OCT-05. Lista maestra: S-02, S-03, S-05, S-07.

Aceptación: Panel con versión, fuente, estado de feed, riesgo, operaciones simuladas y errores. n8n lee servicio vigente. Alertas locales verificadas; canal externo solo si autorizado. Revisar exposición y autenticación.

### OCT-07 · Candidata de entrega y expediente

Dependencias: OCT-04, OCT-05, OCT-06. Lista maestra: V-01, S-01, S-04, S-06, R-01 parcial.

Aceptación: Instalación limpia, respaldo/restauración, pruebas de regresión y recorrido visual. Informe separa software operativo de evidencia de estrategia; conserva bloqueos y pendientes. Sin activar real.

### OCT-08 · Reserva de correcciones y entrega

Dependencias: OCT-07. Lista maestra: S-01, S-06.

Aceptación: Congelar funciones; corregir fallos críticos, entregar ZIP/hashes/manual/relevo y decisión de alcance. Si falta evidencia, entregar herramienta PAPER/investigación con real bloqueado.

## Cómo ahorrar tiempo y tokens

1. Comenzar por `ESTADO_OCTUBRE_2026.json`, esta hoja y las entradas pertinentes de la lista maestra. Leer código del bloque activo; no releer toda la historia ni los ZIP en cada sesión.
2. Mantener un solo bloque de implementación activo y entregas pequeñas que se puedan probar. Agrupar lecturas/búsquedas independientes; reutilizar módulos existentes. No crear agentes adicionales sin petición del usuario.
3. Primer bloque: consolidar servicios y contratos. Evita seguir copiando bases separadas y repetir soluciones. Mantener las versiones publicadas; hacer cambios de producto en una nueva copia.
4. Ejecutar pruebas focalizadas tras cambios y regresión completa al preparar entrega. No repetir suites que ya pasaron sin cambio o sospecha nueva. Limitar salidas y adjuntar archivos largos en vez de volcarlos al chat.
5. Registrar todo ensayo; máximo 12 configuraciones por campaña según A-03. No gastar sesiones buscando rentabilidad por ensayo ilimitado ni abrir repetidamente el final reservado.
6. Una actualización breve al cerrar: entregado, evidencia, bloqueo y siguiente acción. Relevo de máximo una página. La cuota no es un motivo para omitir pruebas de riesgo; partir el bloque si hace falta.
7. Si se observa menos del 15% de cuota semanal disponible, priorizar guardar estado y cerrar una unidad verificable; replanificar tras renovación. Es una regla de trabajo, no un monitor automático.
8. No gastar octubre en rotación de proveedores, mejoras cosméticas, más mercados ni servidores nuevos salvo que desbloqueen la entrega. La ruta gratuita de OmniRoute queda pausada por el cambio de prioridad del usuario.

## Dependencias que sí requieren al usuario

- Antes de un adaptador real: instrumento/proveedor/cuenta, condiciones y costes verificables; no pedir claves por chat. Mientras tanto se puede implementar captura pública y simulación.
- Antes de alertas externas: canal y destinatario. Hasta entonces alertas locales.
- Antes de real: límites completos y autorización específica. Se mantienen las referencias anteriores: 50 EUR, 5 EUR de pérdida acumulada y hasta 1% por operación; no reiniciarlos ni ampliarlos.
- La PC debe estar encendida y el servicio activo para capturar/observar. Esta hoja no crea una tarea recurrente ni mantiene al asistente trabajando entre mensajes.

## Revisiones y desvíos

Revisar al cerrar cada bloque y en la primera sesión disponible a partir del 7, 14, 21 y 28 de octubre. Si hay retraso, reducir funciones aplazables; no integridad de datos, conciliación, bloqueos de riesgo ni pruebas. Si OCT-04 concluye evidencia insuficiente, continuar entregando infraestructura PAPER técnica sin marcar P-04 ni real como terminados. El 24/10 se congela alcance; 28–31 reservado para defectos y empaquetado.

## Actualización persistente

Fuente de trabajo: `C:/Users/marre/Documents/Codex/2026-09-29/vale-ahora-que-tenemos-acceso-a`. `PENDIENTES_PARA_OPERAR_EN_REAL.md` conserva los IDs y es la fuente de requisitos; este plan añade calendario. `ESTADO_OCTUBRE_2026.json` conserva estados, dependencias, estimaciones, evidencia y registro de sesiones. No interpretar fechas como casillas completadas.

Al cerrar sesión: actualizar estado y siguiente acción en JSON; registrar versión y evidencia; tachar en la lista maestra solo requisitos realmente cumplidos; añadir nota al contexto. Si cambia calendario/alcance, aumentar revisión de JSON y Markdown juntos. Guardar copia fechada de ambos en la siguiente entrega. Registrar tokens reales solo cuando la plataforma los proporcione; estimaciones siempre separadas. No crear tareas duplicadas con los mismos IDs.

**Siguiente acción concreta:** OCT-01, inventario de servicios/bases y diseño de migración en nueva copia desde v0.29. Ningún bloque de producto se da por terminado al crear este plan.


## Primera entrega OCT-01 — v0.30 — 2026-10-01
Base de desarrollo vigente: Mrfresh_Trading_Floor_v0.30. Servicio local http://127.0.0.1:8805/; identidad y rutas en /sistema. Lanzador ABRIR_MRFRESH.bat con bloqueo de instancia, reserva previa de puerto y respaldo verificado. Los alias BAT de esta copia conducen a la misma versión. No repite tests ni recalcula laboratorio en cada apertura. Trabajadores históricos y RSS deshabilitados por defecto.

241 pruebas superadas (211 tests/ +30 core_v09). Cinco nuevas prueban bloqueo/liberación, puerto ocupado sin crear bases, identidad/HTTP/cola, restauración con preservación de filas y rechazo de corrupción/destino existente/rutas inseguras. Logs pruebas_v030.log y pruebas_core_v030.log. Respaldo completo restaurado en ../verificacion_v030_20261001; hashes y SQLite verificados; servidor restaurado inicializado en puerto efímero y cerrado. Instancia final 8805 responde; intento duplicado 8806 rechazado. Oficina y /sistema inspeccionados en navegador.

Inventario: CONTINUIDAD/INVENTARIO_v030.json; 24 snapshots de bases anteriores preservados por SQLite. Orígenes v0.17:8780, v0.21:8787, v0.29:8803 conservados. Copia consistente por base, no instantánea transaccional global; no se mezclan saldos/historiales. n8n y búsqueda social siguen pendientes de reconciliación. OCT-01 EN CURSO; S-01/S-04/P-02 no se dan por completos.

Siguiente acción: comparar registros pendientes/activos entre versiones, definir qué historial se conserva como archivo y qué se importa con procedencia; probar coherencia y cambio de lectores antes de retirar servidores anteriores. Después OCT-02, captura BTC actual. Mantener oro-piloto-5 y final reservado. PAPER_ONLY; sin bróker ni órdenes reales. Tokens exactos de sesión: no disponibles; no estimarlos desde cuota.


## Continuación — 2026-10-02 — base v0.30
OpenCode: revisión de sesión local y copia Git repo-mrfreshlab; commit local 907143d, árbol limpio y 522 archivos de producto idénticos byte a byte a v0.30. La sesión informa de respaldo privado en GitHub; esta revisión no verificó el remoto. No hay avance de producto nuevo en esa copia. La carpeta canónica sigue siendo la autoridad; no cambiar de rama activa por el texto de otra sesión.

OCT-01: auditoría de 34 SQLite de v0.17/v0.21/v0.29/v0.30, quick_check correcto en todas; 108 comparaciones de tablas, cinco con diferencias: noticias/estado RSS y una propuesta de v0.21 ausente en v0.30. Evidencia y comparación por identidad: estudios/conciliacion-20261002/audit.json e INFORME.md. Snapshots por base, no transacción global. Ninguna importación, reenvío automático, cambio de lector o apagado de servicio realizado. No cierra OCT-01/S-01/S-04/P-02.

Tres vídeos nuevos de 02-10 revisados con fotogramas cada5s y transcripción local; V01 NVIDIA, V02/V03 FinZon (sin voz reconocible). Inventario/hashes/transcripciones e informe: video-review/update-2026-10-02/. No son estrategias reproducibles ni evidencia para operar. NVIDIA queda candidato opcional de prototipado.

FinZon identificado y sesión web abierta. MCP responde401 sin OAuth; catálogo de plugins sin coincidencia. Preparado consentimiento de Codex limitado a finzon:connect/account:read/market:read/trading:read. Confirmación del usuario pendiente al registrar este estado; NO conectado aún. No guardar tokens ni URLs de autorización temporales. Si el enlace caduca, regenerar OAuth con los mismos scopes. Revisar catálogo/allowlist antes de habilitar herramientas; sin ejecución ni bots ni depósito. Consulta Informe de vídeos para detalles.

Siguiente acción OCT-01: nueva copia para importar diferencias con procedencia y deduplicación, mantener variantes de noticias, archivar estados RSS antiguos y recuperar propuesta sin reactivarla. Probar idempotencia/conflictos antes de cambiar lectores. Base publicada v0.30 intacta; no se creó nuevo ZIP en esta revisión. Real bloqueado.


## FinZon conectado — 2026-10-02 — base v0.30
Usuario confirmó permisos de lectura. OAuth completado por Codex y configuración persistida en ~/.codex/config.toml. Scopes solicitados/consentidos: finzon:connect, account:read, market:read, trading:read. Catálogo autenticado recibido sin error; nueva comprobación del cliente carga exactamente nueve herramientas permitidas de mercado/noticias/cartera/contexto. Herramientas de escritura excluidas por allowlist, incluso las alertas/correos que el servidor publicaba con estos scopes. Credenciales gestionadas por Codex, no copiadas al proyecto.

Evidencia: video-review/update-2026-10-02/finzon_readonly_catalog.json; catálogo original en finzon_authenticated_catalog.json. Verificación de conexión y catálogo; no se ha ejecutado todavía una consulta de precios ni se ha integrado FinZon en el motor del producto. La sesión actual no incorpora dinámicamente las herramientas recién configuradas: si no aparecen al siguiente turno, reabrir la tarea o reiniciar Codex. No repetir OAuth ni ampliar permisos por ese motivo. No habilitar órdenes, bots ni depósitos.

FINZON-LECTURA terminado. FINZON-MRFRESH sigue pendiente: adaptador de datos con procedencia/instrumento/caducidad y pruebas. OCT-01 continúa con importación idempotente de noticias y propuesta heredada en nueva copia; versión publicada v0.30 intacta. No nueva entrega ZIP.


## v0.31 — FinZon como contexto externo — 2026-10-02
Nueva copia desde v0.30 preservada. Servicio 8807, lanzador ABRIR_MRFRESH.bat y alias ABRIR_MRFRESH_V031.bat; pantalla /finzon enlazada desde oficina/investigación. Nueve herramientas de lectura autorizadas en Codex; el producto usa exclusivamente búsqueda de mercados, observación y noticias mediante Codex app-server. Sesión técnica efímera sin turno de IA, sin copiar tokens ni exportar datos privados de cartera. Requiere instalación y OAuth de Codex en este ordenador. GET no consulta al proveedor; actualización manual POST con token/origen, sin trabajadores de red al arrancar.

Cuatro catálogos reales y una observación BTC recibidos; caché separada data/finzon/context.json, procedencia, hash y recepción. Hora del precio no normalizada, sin sustituirla por recepción; caducidad de caché y alarma para aperturas de velas futuras. No alimenta órdenes, históricos, campañas ni comité. Fallos conservan datos antiguos identificados. Noticias no recibidas: PLAN_REQUIRED después de seis consultas gratuitas (una prueba inicial más cinco de integración). No se realizó depósito ni se amplió autorización. Informe ESTUDIO_FINZON_20261002.md: fuente auxiliar útil; cartera real no validada, pendientes costes, recuperación/claves, autorización aplicable y límite de consultas. Cuota de200/semana solo declaración del proveedor.

247 pruebas superadas:217 tests/ y30 core_v09. Seis nuevas prueban veto de herramientas fuera de lista, errores/cuota y datos inválidos, fechas futuras/no inferir hora, caché antigua y conservación ante fallo, actualización parcial y protección HTTP/origen/token. Pantalla inspeccionada en navegador. Evidencias en PRUEBAS_v031.md, pruebas_v031.log, pruebas_core_v031.log y FINZON_LIMITE.json. Preparación de ZIP por respaldo.py y restauración verificable; resultado final de archivo en registro del Escritorio.

Requisito persistente en AGENTS.md: al cerrar cada turno indicar si hace falta reabrir tarea/reiniciar Codex, guardar continuidad antes y no repetir OAuth. Estado actual: la integración del producto funciona mediante el cliente oficial sin reiniciar; catálogo directo de esta conversación aún sin FinZon, reabrir tarea si se desea cargarlo (reiniciar Codex solo si persiste).

OCT-01 sigue abierto. Base activa v0.31; siguiente: migrar con procedencia/idempotencia RSS y propuestas desde las versiones antiguas, sin sumar saldos. Automatización social de este turno registró una segunda propuesta en v0.21: drawdown móvil intradía, solo extracto de búsqueda, reviewed=false; apertura Facebook bloqueada, TikTok robots.txt, Instagram sin candidato verificable. Conservar ambas propuestas al conciliar; nueva evidencia research-inbox/revision_social_20261002_finzon_turno.json. No modificar la automatización para usar v0.31 antes de migrar.

Entrega v0.31 archivada y restaurada correctamente: ver ENTREGA_V031_VERIFICADA.md. Archivo de Escritorio y ambos registros comprobados. Recarga de conversación pendiente para catálogo directo; no requerida para integración del producto. Cuota FinZon sigue bloqueada.


## 2026-10-02 — ciclo conjunto v0.40 y retención confirmada
Usuario confirma conservar v0.11, v0.20 y v0.30. Reglas compartidas publicadas en GitHub: COORDINACION_V040.md y CLAUDE.md. Ramas codex/datos-v040 (backend/datos) y claude/interfaz-v040 (ui_v040 y tests_ui_v040); checkouts distintos y revisión cruzada. Claude aún no ha iniciado trabajo verificado. Próxima entrega v0.40, sin ZIP ni carpetas numeradas por avance.

El trabajo v0.31 y el borrador antes llamado v0.32 están preservados en desarrollo-codex/producto, commit 7210262; base funcional 0.31 con development=true y target_version=0.40, no entrega v0.32. El arranque de desarrollo ya no genera ZIP automáticamente. 221 pruebas del producto y30 del core correctas (251 total). Conciliación:2 propuestas y31 titulares nuevos,375 registros de procedencia; segunda pasada cero nuevos. Datos conciliados y snapshots conservados localmente, no publicados a GitHub automáticamente.

Escritorio/mrfreshlab conserva exactamente3 ZIP verificados:0.11,0.20,0.30. Retirados23 ZIP,501.187.426 bytes liberados. Evidencia RETENCION_HITOS_20261002.json y REGISTRO_VERSIONES.json/.md del Escritorio; archivador actualizado para no reimportar versiones intermedias. Nueve ZIP de distribución se excluyeron del árbol actual de Git;48 ZIP fuente BTC preservados. No se reescribió historia Git. Las carpetas legacy y copias de Documents no se han eliminado: pendientes de inventario/migración, algunas sirven procesos activos.

OCT-01 sigue abierto: terminar traslado de lectores n8n/social, verificar base única y retirar copias legacy solo después. No se han habilitado órdenes reales ni cambiado límites. Siguiente acción Codex: concluir lectores; Claude: comenzar interfaz usando contratos/LECTURAS_V040.md. Recarga necesaria: no para estas reglas. El catálogo directo FinZon opcional sigue requiriendo reabrir si se desea cargarlo; el producto no depende de ello.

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

## 2026-10-02 — ficha pública y sesiones de captura BTC
- [x] OCT-02-FICHA-PUBLICA · exchangeInfo BTCUSDT spot consultado, identidad y filtros básicos validados, filtros originales conservados; unidades BTC/USDT y UTC explícitas. Comisiones/elegibilidad de cuenta desconocidas, ejecución deshabilitada. Evidencia desarrollo-codex/estudios/captura-btc/SUPERVISOR_20261002.json. No completa D-01 operativo.
- [x] OCT-02-SUPERVISOR · Captura por sesiones acotadas, exclusión entre procesos, máximo3fallos transitorios consecutivos, espera progresiva/Retry-After;403/418 e integridad paran. Respuestas originales con SHA256 y registro de URL/recepción, máximo100MB sin borrado automático.16pruebas correctas; sesión real2consultas y verificación final1consulta;1079velas acumuladas. Sesiones terminadas, no queda capturador indefinido ni tarea programada nueva.

OCT-02 sigue parcial: falta contrato/API con Claude, validación operativa de instrumento/costes y veto conectado a PAPER actual. Siguiente: exponer estado de captura de solo lectura con contrato acordado y comprobar desconexión/caducidad de extremo a extremo. Manual estudios/captura-btc/CAPTURA_SUPERVISADA.md en rama Codex. No nuevo ZIP ni cambios en UI. Recarga necesaria:no; no se ha modificado el servidor8809.

## 2026-10-03 — estado BTC conectado al servidor
- [x] OCT-02-API-LECTURA · GET/api/btc-capture y campo btc_capture en api/system/health, sin red ni crear bases al leer; resumen en/sistema. Lectura SQLite solo lectura, caducidad recalculada; ausencia EMPTY, almacenamiento dañado BLOCKED y cantidades desconocidas null. modeOBSERVATION_ONLY y execution_eligible=false siempre. Contrato contratos/BTC_CAPTURA_V040.md disponible en rama Codex; adopción por Claude pendiente.
- [x] OCT-02-API-PRUEBAS ·241pruebas tests/ correctas (20BTC incluidas,4HTTP):fresco→caducado, desconexión conservando datos, DB dañada y consulta vacía sin crear captura. En8809 real se comprobó STALE→FRESH tras nueva captura,1100velas. Evidencia estudios/captura-btc/API_BTC_20261003.json. Servicio reiniciado; RSS permanece habilitado, workers apagados y dinero real bloqueado.

Claude ha publicado bloque1 de panel de estado en origin/claude/interfaz-v040, commitfb6616b, con solicitud de servir/estado y sus archivos. Su relevo declara16pruebas en su entorno; Codex aún no ha revisado ni integrado esa UI. Archivos de Claude intactos. Siguiente: revisar su entrega y conectar rutas acordadas sin duplicar su trabajo; mantener validación operativa/costes y veto a PAPER actual pendientes. OCT-02 sigue parcial. Sin ZIP ni nueva entrega. Recarga necesaria:no; backend actualizado ya cargado. Recargar/sistema para ver el resumen.

## 2026-10-03 — PR de Claude creado (v0.40 en desarrollo)
- [x] COORD-PR-CLAUDE · Formulario completado y PR #1 abierto: https://github.com/marrerohidalgofredd-pixel/mrfreshlab/pull/1 . Rama claude/interfaz-v040 hacia main, commit fb6616b, 8 archivos. Estado Open verificado en GitHub. No fusionado.
Las 16 pruebas son declaradas por Claude; Codex todavía no las ha reproducido. Siguiente: revisión cruzada del PR y validación de la interfaz con el servidor antes de integrar. OCT-02 sigue en curso; sin nuevo ZIP ni cambios de producto. Recarga necesaria: no.

## 2026-10-03 — rutas del panel y revisión cruzada (v0.40 en desarrollo)
- [x] COORD-UI-RUTAS · Codex preparó /estado y recursos explícitos con Host/no-store/nosniff; ausencia de UI devuelve 503. 245 pruebas backend correctas, 4 nuevas. Archivos exactos de Claude servidos por make_server en bases temporales y verificados por hash. Evidencia desarrollo-codex/estudios/revision-ui/VERIFICACION_20261003.json y REVISION_20261003.md.
- [x] COORD-UI-REVISION-INICIAL · PR #1 fb6616b revisado sin editar UI: 5 pruebas estáticas correctas; 11 de navegador omitidas (Playwright ausente). Dos correcciones solicitadas en relevo: bloqueo real mostrado como confirmado con system caducado y fallback FinZon que no se renueva. No aprobación ni fusión.
Siguiente: Claude corrige esos casos y añade pruebas; Codex revisa nuevo commit y verifica integración visual. OCT-02 sigue parcial (costes/validación operativa y veto PAPER pendientes). Servicio8809 no reiniciado; /estado aún no publicado en él. Sin ZIP. Recarga necesaria: no.

## 2026-10-03 — ficha BTC: validación estructural reforzada (v0.40 desarrollo)
- [x] OCT-02-FICHA-VALIDACION · Rechazo de respuestas mal formadas, filtros duplicados, números inválidos/no finitos y límites mínimos/máximos contradictorios. Se conservan reglas desconocidas y ceros sin inferir autorización. Cinco pruebas nuevas, incluidas combinaciones de entradas defectuosas. Ficha original archivada validada por SHA256 y 11 filtros conservados; evidencia desarrollo-codex/estudios/captura-btc/FICHA_VALIDACION_20261003.json. No es una nueva consulta de mercado.
Claude sigue en fb6616b; correcciones de UI pendientes. No se modificaron sus archivos. Ficha de investigación sigue execution_eligible=false, comisiones y elegibilidad desconocidas. D-01 y OCT-02 no completos. Siguiente Codex: evaluación explícita de preparación para PAPER que detalle bloqueos por instrumento/costes/datos, antes de conectar dimensionamiento. Servicio8809 sin reiniciar y sin nuevas capturas. Sin ZIP. Recarga necesaria: no.
Validación final: 250 pruebas tests/ correctas en 40,244 segundos; evidencia producto/pruebas_ficha_btc.log. Sin pruebas omitidas en esa suite.

## 2026-10-03 — motor determinista de diagnóstico PAPER (v0.40 desarrollo)
Preferencia persistente del usuario: avanzar el producto y convertir tareas repetidas en motores automáticos con evidencia; reservar IA/tokens para excepciones y decisiones. Automatizar validaciones en código, no eliminarlas. No crear bucles de IA para comprobaciones que pueda resolver el software.
- [x] OCT-02-DIAGNOSTICO-MOTOR · paper_readiness.py: lectura local sin red ni IA, ficha/caducidad de datos, lista explícita de bloqueos de costes, EUR/USDT, reglas, estrategia y riesgo. Informe atómico con exclusión; huella estable y changed=false al repetir sin cambios. Nunca autoriza PAPER/real. 256 pruebas correctas (6 nuevas). Dos ejecuciones con datos locales: changed=true y luego false; CURRENT_DATA caducado. Evidencia desarrollo-codex/estudios/captura-btc/DIAGNOSTICO_20261003.json y DIAGNOSTICO_PAPER.md.
Aún es un comando de una ejecución: falta conectarlo al supervisor/n8n y al veto del futuro ejecutor. No declararlo monitor programado ni OCT-02 completo. Siguiente: conectar diagnóstico al supervisor, avisar solo cambios/fallos y conservar cada bloqueo; costes y revisión de estrategia siguen pendientes. Claude continúa fb6616b, sin tocar su trabajo. Servicio8809 no reiniciado; sin ZIP. Recarga necesaria: no.
Avisos sociales 01:21/07:22UTC atendidos juntos al retomar, con identidad8809 verificada; búsqueda sin candidatos verificables de IG/FB/TikTok, 0 propuestas nuevas y ningún vídeo visto/escuchado. research-inbox/revision_social_20261003.json; no afirmar ejecución a la hora exacta de los avisos.

## 2026-10-03 — diagnóstico conectado al supervisor (v0.40 desarrollo)
- [x] OCT-02-DIAGNOSTICO-SUPERVISOR · Arranque, cada actualización y cierre de sesión ejecutan diagnóstico local automáticamente. session.json incluye bloqueos; last_change.json solo cambia si hay novedades. Un fallo del diagnóstico detiene la sesión con DIAGNOSTIC_ERROR. 260 pruebas correctas (4 nuevas de integración). Prueba pública acotada a 1 captura: 578 velas nuevas, 1678 acumuladas, FRESH al cierre y PAPER bloqueado. Sesión STOPPED, sin proceso indefinido. Evidencia desarrollo-codex/estudios/captura-btc/SUPERVISOR_DIAGNOSTICO_20261003.json.
Los informes tienen fecha: no se actualizan fuera de sesión ni durante esperas. Sin n8n/avisos externos nuevos; no conectado al ejecutor ni UI todavía. Siguiente: exponer diagnóstico con caducidad recalculada para lectores y futura interfaz; costes, reglas operativas, revisión de estrategia y veto de PAPER actual pendientes. OCT-02 sigue parcial. Sin ZIP; no se tocaron archivos de Claude ni se reinició8809. Recarga necesaria: no.

## 2026-10-03 — consulta actual del diagnóstico PAPER (v0.40 desarrollo)
Implementado GET /api/paper-readiness en rama Codex: evalúa captura/ficha al consultar, no reutiliza el informe anterior, no escribe archivos ni consulta proveedores. Contrato contratos/PAPER_DIAGNOSTICO_V040.md para futura adopción por Claude/n8n. data_ready no autoriza PAPER ni real. Servidor probado en instancias temporales; 8809 conserva el proceso anterior y requiere cargar el backend nuevo en el siguiente reinicio controlado.
Siguiente: desplegar backend actualizado en8809 y conectar lector n8n al diagnóstico, con identidad y avisos solo ante cambios/fallos. Faltan costes/reglas/conversión/estrategia/veto; OCT-02 parcial. Claude sigue fb6616b. Sin ZIP. Recarga de Codex necesaria: no.
Capturas del usuario publicadas en PR #1, comentario https://github.com/marrerohidalgofredd-pixel/mrfreshlab/pull/1#issuecomment-5967971649 ; no equivalen a aprobar revisión ni fusionar.
- [x] OCT-02-DIAGNOSTICO-API · 264 pruebas correctas (4 nuevas HTTP): caducidad recalculada pese a informe guardado, lectura sin cambios en archivos, datos dañados bloqueados y protección Host/POST. Evidencia producto/pruebas_readiness_http.log. Implementación verificada; despliegue8809 pendiente.

## 2026-10-03 — lector n8n y backend actualizados (v0.40 desarrollo)
- [x] OCT-02-DIAGNOSTICO-DESPLIEGUE · Servicio8809 reiniciado ordenadamente, PID39808 e identidad d89d601a145524a4; /sistema revisado en navegador y /api/paper-readiness responde. RSS habilitado, workers apagados, real false.
- [x] OCT-02-DIAGNOSTICO-N8N · Flujo existente mrfreshPaperStatus ampliado con GET diagnóstico tras guardia de identidad. Exportación previa, importación oficial y ejecución real success comprobadas. Cinco casos de guardia correctos. Evidencia desarrollo-codex/estudios/captura-btc/N8N_DIAGNOSTICO_20261003.json. Manual; no programación ni avisos externos nuevos.
Preferencia del usuario: revisar y usar los conectores útiles. Inventario: FinZon disponible (cuota agotada según última comprobación), GitHub figura instalado en catálogo, navegador y CLI local disponibles; búsqueda no encontró conector n8n. n8n opcional para programación/avisos, Python mantiene validación/riesgo. No automatizar consultas repetidas sin utilidad ni consumir IA para monitorización determinista.
Nuevo commit Claude9e0f8b1 añade detalle de propuestas; no revisado ni integrado. Siguiente: revisar esa entrega y los dos hallazgos anteriores, completar validación operativa de costes/conversión/reglas para PAPER. Captura sigue por sesiones, sin monitor permanente. Sin ZIP. Recarga necesaria: no; backend ya actualizado.

## 2026-10-03 — revisión reproducible de entrega Claude0edd6d4
- [x] COORD-UI-REVISION-DETALLE · Revisada entrega0edd6d48e08c91de28684d10643b94f397a0cc20: 6 pruebas estáticas correctas,33 de navegador omitidas por Playwright ausente; recursos exactos servidos con backend aislado. Dos defectos previos reproducidos automáticamente en Node (no navegador): bloqueo real afirmado con system fallido y fallback FinZon reteniendo FIRST tras recibir SECOND. No aceptar ni fusionar aún. Evidencia desarrollo-codex/estudios/revision-ui/REVISION_0edd6d4.md, REGRESION_ESTADO_20261003.json y VERIFICACION_0edd6d48e08c.json.
Nuevo comprobador herramientas/revisar_estado_ui.cjs ejecuta lógica original con doble mínimo; salida1 indica defectos reproducidos. No modifica archivos de Claude. Verificador HTTP acepta --revision y conserva evidencia por commit. Automatiza esta revisión para no repetir lectura manual.
Siguiente: Claude corrige los dos casos y actualiza pruebas/relevo; Codex puede avanzar costes/conversión/reglas operativas de PAPER mientras tanto. Servicio8809 y n8n siguen como estaban. Sin ZIP ni fusión. Recarga necesaria: no.

## 2026-10-03 — preparación de despliegues Vercel (v0.40 desarrollo)
- [x] DESPLIEGUE-PREFERENCIA · Preferencia del usuario registrada y procedimiento preparado en DESPLIEGUE_VERCEL.md; plugin instalado/habilitado según catálogo, cuenta y destino no verificados. CLI ausente de PATH y sin vínculo .vercel en rama Codex. .vercel/ excluido de Git. Sin despliegue, integración Git automática ni cambios de UI.
- [ ] DESPLIEGUE-ADAPTACION · Al solicitar publicar: verificar cuenta/destino, separar interfaz/API, resolver almacenamiento duradero y trabajadores, autenticar acceso y comprobar preview. El servidor local con SQLite y bucles no se traslada sin adaptación.
Trabajo PAPER en curso conservado: producto/paper_sizing.py y tests/test_paper_sizing.py sin commit, 8 pruebas focalizadas correctas durante este turno; escenarios explícitos, sin fuentes de costes/FX verificadas ni conexión al ejecutor. No dar OCT-02 por cerrado.
Siguiente: retomar revisión y pruebas del dimensionamiento, documentar contrato y conectar solo tras validar fuentes/reglas; revisión UI de Claude sigue pendiente. Vercel se usará cuando se pida desplegar. Sin ZIP. Recarga necesaria: no; esta preparación no exige reiniciar.

## 2026-10-03 — dimensionamiento de escenarios PAPER (v0.40 desarrollo)
- [x] OCT-02-DIMENSIONAMIENTO-ESCENARIOS · paper_sizing.py calcula compras spot BTCUSDT con costes de ambas piernas, spread/deslizamiento, FX EUR/USDT, mínimos/máximos y redondeo conservador. Riesgo <=1% de min(50,equity), máximo inicial0.50EUR, pérdida acumulada5EUR y reservas descontadas. Fechas negativas/futuras/caducadas rechazadas. No valida por sí mismo la fuente suministrada ni permite ejecución.
- [x] OCT-02-DIMENSIONAMIENTO-PRUEBAS ·12 pruebas focalizadas y suite completa276 correctas en43.461s. Evidencia producto/pruebas_dimensionamiento.log, estudios/captura-btc/DIMENSIONAMIENTO_20261003.json y contrato contratos/PAPER_DIMENSIONAMIENTO_V040.md en rama Codex.
Siguiente: libro persistente de riesgo PAPER y reservas atómicas, fuentes verificadas de tarifas/FX y reglas antes de conectar al ejecutor. COST_MODEL/EUR_QUOTE_CONVERSION/OPERATING_RULES/PAPER_RISK_GATE siguen bloqueados; OCT-02 parcial. Sin endpoint/UI nuevos, sin tocar archivos de Claude, sin reiniciar8809 ni desplegar Vercel. No ZIP. Recarga necesaria: no.

## 2026-10-03 — reservas persistentes aisladas (v0.40 desarrollo)
- [x] OCT-02-RESERVAS-BASE · paper_reservations.py: riesgo/efectivo reservados atómicamente en SQLite, ID idempotente, cancelación previa a ejecución y auditoría en la misma transacción. Reabrir conserva reservas; ausencia del archivo no reinicia presupuesto. Solo libro técnico de prueba, capital fijo50EUR.
- [x] OCT-02-RESERVAS-PRUEBAS ·7 pruebas focalizadas correctas (0.429s):20 solicitudes concurrentes, efectivo, persistencia, reintentos/conflictos, cancelación y rollback por fallo de auditoría; archivo ausente/versión inválida. Evidencia código de pruebas y contratos/PAPER_RESERVAS_V040.md. No nueva ejecución de suite completa.
Pendiente: pérdidas/equity persistentes y bloqueo al suelo, transiciones ejecución/cierre y conciliación; conexión conservadora al dimensionamiento y tarifas/FX verificadas. Este bloque no completa el libro de riesgo ni habilita PAPER_RISK_GATE. Sin endpoints, cambios Claude, reinicio8809, despliegue ni ZIP. Recarga necesaria: no.

## 2026-10-03 — pérdidas persistentes y dimensionamiento integrado (v0.40 desarrollo)
- [x] OCT-02-RIESGO-PERDIDAS · Libro técnico esquema2: resultado neto sintético liquidado una sola vez, equity realizada persistente, bloqueo al llegar a45EUR o superar pérdida reservada. Ganancias posteriores no rearman. Cancelación no admite liquidaciones completadas; fallo de auditoría revierte todo. Esquema1 se rechaza sin borrar/migrar.
- [x] OCT-02-RIESGO-DIMENSIONAMIENTO · size_and_reserve calcula con saldo/reservas del libro y reserva en la misma transacción. No permite reemplazar presupuesto con datos del solicitante. Redondeo de importes consumidos hacia arriba al céntimo; reintentos idénticos no recalculan ni duplican.
- [x] OCT-02-RIESGO-INTEGRACION-PRUEBAS ·13 pruebas focalizadas y289 de suite completa correctas en45.050s. Evidencia producto/pruebas_riesgo_persistente.log y estudios/captura-btc/RIESGO_PERSISTENTE_20261003.json; contratos PAPER_RESERVAS_V040.md y PAPER_DIMENSIONAMIENTO_V040.md actualizados.
Siguiente: valoración de posiciones abiertas, conciliación/transiciones del ejecutor PAPER y fuentes verificadas de costes/FX. Integración terminada entre módulos técnicos; no conectada aún al servicio8809 ni a cuentas/feed de ejecución. PAPER_RISK_GATE sigue bloqueado. No UI Claude, órdenes reales, despliegue ni ZIP. Recarga necesaria: no.

## 2026-10-03 — circuito de riesgo conectado al servicio (v0.40 desarrollo)
- [x] OCT-02-RIESGO-SERVICIO · GET /api/paper-risk, POST initialize/run-scenario con guardias locales/token. PaperRiskService ejecuta cálculo→reserva→stop sintético→pérdida persistente, recuperable por mismo ID tras interrupción. Base aislada paper_risk_scenarios.db; no mezcla ejecutor heredado ni histórico. Contrato PAPER_RIESGO_HTTP_V040.md.
- [x] OCT-02-RIESGO-HTTP-PRUEBAS ·4 pruebas HTTP nuevas y293 completas correctas en48.880s. Fallo entre reserva/liquidación recuperado sin duplicar, caducidad/token/fuente/base dañada comprobados. Evidencia estudios/captura-btc/RIESGO_HTTP_20261003.json y producto/pruebas_riesgo_http.log.
- [x] OCT-02-RIESGO-SERVICIO-CARGADO ·8809 actualizado, PID2412, identidad d89d601a145524a4. API verificada e inicialización explícita del libro con50EUR sintéticos, sin pérdidas/reservas. /sistema recargado y estado comprobado en navegador integrado; no cambios visuales. Workers apagados/RSS habilitado. El nuevo libro runtime no se añade a Git.
Siguiente: fuentes de costes/FX verificadas, valoración de posiciones abiertas y ejecutor PAPER actual con conciliación. Este circuito HTTP es un ensayo de stop con supuestos, no PAPER del mercado actual ni cuenta real. PAPER_RISK_GATE sigue bloqueado. No se tocó UI de Claude ni se desplegó en Vercel. Recarga necesaria: no; backend ya cargado.

## 2026-10-03 — cotizaciones públicas y valoración indicativa (v0.40 desarrollo)
- [x] OCT-02-COTIZACIONES-PUBLICAS · public_quotes.py obtiene BTCUSDT/EURUSDT bid/ask y cantidades, archiva original/SHA256 e inicio/recepción. Consulta real correcta sin claves; evidencia estudios/captura-btc/COTIZACIONES_20261003.json. provider_quote_time desconocido, no precio continuamente vigente.
- [x] OCT-02-VALORACION-INDICATIVA · Valoración LONG BTC en EUR con bid BTC, ask EURUSDT, profundidad de ambas piernas, costes explícitos y caducidad5s.6 pruebas focalizadas correctas; costes siguen no verificados. Contrato COTIZACIONES_VALORACION_V040.md. No se conecta aún a saldo/equity persistente ni ejecutor actual.
- [x] COORD-UI-P1-P2-CORREGIDOS · Claude9f6e8d5 resuelve los2defectos; comprobador Node accepted=true y6 estáticas correctas.40 navegador omitidas por Playwright ausente. Evidencia estudios/revision-ui/REVISION_9f6e8d5.md y VERIFICACION_9f6e8d503c6c.json. Sin fusión ni aprobación global de UI.
Pregunta al usuario pendiente: plataforma/cuenta elegida para condiciones aplicables. No se necesitan depósitos para continuar PAPER. Mientras no responda, mantener datos públicos y costes hipotéticos claramente etiquetados. No inferir tarifas ni elegibilidad de España a partir de un par público.
Siguiente: integración de marcas/posiciones con riesgo persistente y conciliación, fuentes de tarifas verificadas; revisión navegador UI. OCT-02 y PAPER actual no completos. Servicio8809 sin cambios ni reinicio; sin ZIP. Recarga necesaria: no.
