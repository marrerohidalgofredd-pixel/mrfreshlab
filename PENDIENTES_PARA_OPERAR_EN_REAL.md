# MRFRESHlab — lista maestra para llegar a operación real

Actualizada: 30 de septiembre de 2026. Base revisada: v0.29. Estado: **PAPER_ONLY; operación real NO habilitada**.

Este es el registro canónico de pendientes entre sesiones, recargas de contexto y versiones. Es una hoja de trabajo del proyecto, no una declaración de rentabilidad ni una autorización para operar. La documentación de versiones antiguas es histórica; esta lista prevalece para ordenar los próximos pasos, sin borrar esa historia.

## Cómo retomar y tachar el progreso

1. Leer este archivo, `CONTEXTO_MRFRESHLAB.md` y `CONTINUIDAD/PROGRESO_ACTUAL.json` de la última entrega. Comprobar cuál es la entrega vigente; no confundir varios servidores abiertos.
2. Elegir un pendiente con sus dependencias resueltas. Desde2026-10-02 trabajar en rama y checkout propios, siguiendo COORDINACION_V040.md; conservar datos y los hitos autorizados, sin copias numeradas por avance.
3. Mantener `[ ]` mientras falte alguna condición. Añadir `EN CURSO`, `BLOQUEADO: motivo` o `PARCIAL: alcance` al texto si procede. No tachar por haber hecho un diseño, una pantalla o una prueba simulada.
4. Cambiar a `[x]` solo cuando se cumpla el criterio indicado. Añadir en la misma entrada: `Completado: fecha · versión · evidencia: archivo/informe/prueba`. Los IDs son estables: no renumerarlos ni reutilizarlos.
5. Registrar decisiones, resultados negativos, bloqueos y siguiente acción en la bitácora del final. Un resultado negativo puede completar un estudio; no aprueba una estrategia.
6. Si algo terminado deja de funcionar, reabrirlo y conservar el motivo y la evidencia anterior. No borrar tareas descartadas: anotar `NO APLICA`, alcance y decisión que lo justifica; no presentarlas como implementadas.
7. Actualizar este archivo y el contexto al cerrar cada avance; incluir una copia fechada en el respaldo de la siguiente entrega. Este archivo del espacio de trabajo sigue siendo la fuente principal.
8. Antes de una activación real, revisar todos los requisitos aplicables al alcance elegido y obtener la autorización concreta del usuario. Las autorizaciones anteriores para desarrollar no sustituyen esa activación.

**Leyenda:** `P0` requisito del primer piloto real cuando aplique a su alcance; `P1` ampliación/estudio solicitado; `P2` mejora posterior. No hace falta terminar todos los mercados ni toda la decoración para un piloto acotado, pero ningún mercado puede activarse heredando la aprobación de otro.

## Base ya disponible — no volver a construirla desde cero

- [x] BASE-01 — Laboratorio histórico BTC con cuatro plantillas, costes y separación temporal. Evidencia: v0.14, `research_lab.py`; histórico reutilizado, no muestra virgen.
- [x] BASE-02 — Cuentas, grupos y registros PAPER separados de demo, controles e idempotencia interna. Evidencia: v0.15, `execution/` y `CONTINUIDAD/API_EXECUTION.md`. No prueba conexión a un bróker.
- [x] BASE-03 — Oficina 3D y visualización de eventos del histórico. Evidencia: v0.16–v0.18; animaciones ilustrativas identificadas.
- [x] BASE-04 — Circuito histórico de decisiones, riesgo, simulación y memoria de experiencias. Evidencia: v0.17, `paper_cycle.py`. Separado del mercado actual.
- [x] BASE-05 — Catálogo versionado, estados, evaluación e historial. Evidencia: v0.18 y v0.20, `strategy_catalog_v020.py`.
- [x] BASE-06 — Cola persistente de variantes acotadas con pausa y cancelación. Evidencia: v0.19, `experiment_queue.py`.
- [x] BASE-07 — Robustez exploratoria: subventanas, costes adversos y bootstrap diagnóstico. Evidencia: v0.20, `robustness.py`. No es walk-forward completo ni validación de rentabilidad.
- [x] BASE-08 — Cubículo de investigación, bandeja de tres mercados, filtro y comité por reglas con revisión humana. Evidencia: v0.21, `research_desk.py`. El expediente final permanece bloqueado para real.
- [x] BASE-09 — RSS de tres fuentes y búsqueda social programada en Codex. Evidencia: `CONTINUIDAD/PRUEBAS_v021.md`; 75 titulares en la comprobación y automatización `investigaci-n-social-mrfreshlab`. Sin APIs sociales ni garantía de acceso a vídeos.
- [x] BASE-10 — n8n local instalado y flujo de lectura ejecutado. Evidencia: `n8n-local/LEEME.md`; flujo original lee v0.17:8780. No supervisa todavía todo el proyecto.
- [x] BASE-11 — Revisión del material de vídeo disponible. Evidencia: `video-review/REVISION_Y_PLAN.md`; NPEM1481 revisado mediante transcripción y muestreo visual. Otros dos archivos son miniaturas.
- [x] BASE-12 — v0.21 verificada y respaldada. Evidencia: `CONTINUIDAD/PRUEBAS_v021.md`, 137 pruebas de integración/unidad + 30 del core, revisión de navegador; ZIP y SHA256 en `outputs/`. Estas pruebas del software no acreditan rentabilidad.

## 1. Definir el primer alcance y los criterios de aceptación

- [ ] A-01 · P0 — Acordar el primer piloto: mercado, instrumento exacto, modalidad, estrategia, cuenta, plataforma y horario. Terminado cuando exista una ficha aprobada; no elegir implícitamente entre oro spot/CFD, futuros o ETF. PARCIAL 2026-09-30: usuario prioriza BTC y mantiene oro/índices; reside en España y no tiene cuenta. Faltan producto/proveedor, cuenta, estrategia y horario. Ver estudios/PERFIL_Y_VIABILIDAD_INICIAL.md.
- [ ] A-02 · P0 — Acordar capital máximo autorizado y límites por operación, día, semana, pérdida acumulada, exposición, posiciones y apalancamiento si aplica. Terminado con configuración versionada y aceptada por el usuario; no fijar importes por su cuenta. PARCIAL 2026-09-30: capital disponible 50 EUR, sin afectar gastos esenciales; pérdida total indicada 5 EUR (10%, no 1%). Usuario fija hasta 1% por operación, interpretado como pérdida con costes (0,50 EUR sobre 50 EUR); impuesto en simulador v0.24 con base conservadora min(capital inicial, actual); no conectado a ejecución real. Falta base del porcentaje al cambiar capital, límites diarios/semanales, definición completa del control y comprobar viabilidad de mínimos/costes; sin activación real. Objetivo 250 EUR registrado como aspiración, no rentabilidad prometida.
- [x] A-03 · P0 — Definir antes de seleccionar estrategias los criterios de aceptación: periodos, muestra mínima justificada, costes, riesgo, estabilidad y causas de descarte. Terminado con protocolo congelado y tratamiento explícito de evidencia insuficiente. Completado: 2026-09-30 · documentación research-docs-1 (aplicación v0.21 sin cambios) · evidencia: `estudios/PROTOCOLO_EVALUACION_v1.md` y su hash en `estudios/MANIFIESTO_ESTUDIOS_2026-09-30.json`. Protocolo definido y congelado; implementación y validación siguen en V/P, sin aprobación de estrategia.
- [ ] A-04 · P0 — Elegir bróker/proveedor compatible y verificar sus condiciones vigentes, disponibilidad para el usuario, datos, automatización y restricciones del producto. Terminado con documentación oficial fechada y comprobación de la cuenta; no guardar claves en el informe.
- [ ] A-05 · P0 — Establecer quién revisa, quién autoriza, quién puede parar y cuándo se exige nueva aprobación. Terminado con procedimiento y alcance de permisos documentados; el comité actual son reglas, no revisores independientes.

## 2. Datos y motor para varios mercados

- [ ] D-01 · P0 — Crear una ficha de instrumento: símbolo/proveedor, divisa, calendario/zona horaria, tamaño, tick, redondeo, volumen mínimo y restricciones. Terminado cuando el motor rechace unidades y órdenes incompatibles. Depende de A-01/A-04. PARCIAL 2026-09-30: `estudios/FICHA_INSTRUMENTO_PLANTILLA.json` creada con campos desconocidos y ejecución deshabilitada; falta completar instrumento y validar rechazo de órdenes en motor.
- [ ] D-02 · P0 — Incorporar datos históricos del instrumento elegido con origen, permiso de uso, fechas, hash y versiones. Terminado con dataset reproducible y auditoría de huecos, duplicados, fechas y valores inválidos. PARCIAL 2026-09-30 · v0.27: adquirido/auditado BTCUSDT1h 48 meses;35.063 velas y48 checksums oficiales,1h ausente sin rellenar. Evidencia data/history/BTCUSDT_1h_2022-09_2026-08/manifest.json; falta D-05 e instrumento operativo.
- [ ] D-03 · P0 — Reservar datos independientes no usados para elegir reglas o parámetros. Terminado con separación de desarrollo/selección/evaluación final y registro de cada acceso; el BTC actual no cumple por sí solo esta condición.
- [ ] D-04 · P0 — Adaptar PnL, dimensionamiento y costes al producto: spreads, comisiones, deslizamiento y financiación/rollover cuando correspondan. Terminado con ejemplos contrastados con la especificación del proveedor y pruebas de unidades; no reutilizar sin cambios el modelo BTC.
- [ ] D-05 · P0 — Definir política de huecos, datos retrasados, sesiones cerradas y correcciones. Terminado cuando datos incompletos o caducados impidan nuevas entradas y el motivo quede registrado. INCIDENCIA v0.27: hueco oficial2023-03-24 13:00–14:00 UTC y cierre anterior anticipado; motor actual bloquea el nuevo conjunto. Implementar política causal sin inventar velas. AVANCE2026-09-30 · v0.28: diagnóstico auxiliar interrumpe ante exposición incierta y reanuda plano tras101 velas completas; falta integración campañas/datos actuales/correcciones. Ver CONTINUIDAD/PRUEBAS_v028.md. AVANCE2026-09-30 · v0.29: política integrada en nuevas campañas diagnósticas, INCOMPLETE persistente impide avance; toda campaña de huecos sin permiso de final. Resto D-05 pendiente.
- [ ] D-06 · P0 — Conectar datos actuales con marcas de tiempo y detección de desconexiones. Terminado con prueba de captura/reconexión y reproducción del mismo flujo sin duplicar eventos.
- [ ] D-07 · P1 — Ampliar el motor más allá de las cuatro plantillas y sus supuestos actuales: temporalidades, posiciones cortas y mecánicas específicas solo cuando una estrategia lo necesite. Terminado por capacidad, con reglas explícitas y pruebas; no habilitar productos solo añadiendo su nombre a la interfaz.

## 3. Estudio específico del oro

El oro es una línea de estudio nueva solicitada. No hay todavía dataset ni estrategia de oro aprobada en la entrega. Los parámetros concretos del instrumento deberán verificarse con fuentes oficiales al elegir proveedor; aquí no se presuponen especificaciones ni rentabilidad.

- [ ] ORO-01 · P1/P0 si entra en el piloto — Comparar las vías de acceso que interesen al usuario: XAUUSD según proveedor, futuros de oro/contratos de menor tamaño si están disponibles y ETF vinculados al oro. Terminado con diferencias de exposición, datos, costes, sesiones y ejecución, y elección registrada. PARCIAL 2026-09-30: comparación con fuentes oficiales en `estudios/ORO_COMPARATIVA_v1.md`; falta elección registrada, por lo que no se tacha.
- [ ] ORO-02 · P1/P0 — Obtener histórico y datos actuales del instrumento elegido; revisar bid/ask cuando sea necesario. Terminado con D-01 a D-06 aplicados al oro y procedencia comprobable. PARCIAL 2026-10-01 · oro-piloto-1: muestra XAU/USD Dukascopy, 113 BID +113 ASK de 21–25 septiembre; originales y auditoría en `estudios/oro-piloto-1`. Fuente provisional solo investigación; faltan histórico amplio, datos actuales, calendario y ficha ejecutable.
- [ ] ORO-03 · P1/P0 — Resolver mecánicas del vehículo: financiación y especificaciones si es CFD; vencimientos, roll y precios negociables si es futuro; ajustes/eventos del fondo si es ETF. Terminado con simulaciones que distingan series de análisis y precios ejecutables, según corresponda.
- [ ] ORO-04 · P1 — Estudiar hipótesis sobre sesiones, volatilidad, liquidez, noticias macro y relación con otras variables. Terminado con datos alineados por fecha de disponibilidad, resultados y limitaciones; una correlación observada no se convertirá automáticamente en señal.
- [ ] ORO-05 · P1 — Formular y comparar reglas candidatas para oro con una referencia simple, sin seleccionar solo el mejor resultado. Terminado con todas las pruebas registradas, costes realistas y parámetros congelados antes de la evaluación final.
- [ ] ORO-06 · P1/P0 — Validar candidatos de oro en periodos independientes, escenarios adversos y PAPER con datos actuales. Terminado con informe de aceptación/rechazo contra A-03. Aprobar BTC no aprueba oro.
- [ ] ORO-07 · P1/P0 — Evaluar la exposición conjunta del oro con las posiciones ya autorizadas. Terminado con límites y veto de cartera antes de habilitar entradas simultáneas.

## 4. Estudios pendientes de los otros mercados

- [ ] M-01 · P1/P0 si es el piloto — BTC: ampliar historia/regímenes y evaluar las plantillas sobre datos independientes; documentar la diferencia entre spot y derivados antes de elegir. Terminado con informe nuevo, no reaprovechando la evaluación ya vista como prueba final.
- [ ] M-02 · P1 — Otras criptomonedas: seleccionar universo, calidad/liquidez y datos; añadir financiación y reglas de derivados solo si aplica. Terminado por símbolo con evaluación independiente y costes propios.
- [ ] M-03 · P1/P0 si es el piloto — Índices y futuros: elegir contratos/proveedor, incorporar sesiones, vencimientos, roll, ticks, márgenes y costes verificados. Terminado con backtest y PAPER específicos del contrato; una serie continua no basta para demostrar fills ejecutables.
- [ ] M-04 · P1 — Completar la comparación pendiente de diez acciones y estrategias complementarias. Terminado con universo y fechas fijados, ajustes corporativos, datos disponibles en cada fecha, tratamiento del sesgo de supervivencia y tabla comparable de resultados/costes/riesgo.
- [ ] M-05 · P1 — Alimentar los diez departamentos según su función: selección, DCF, riesgo, resultados, cartera, técnico, dividendos, competencia, patrones y macro. Terminado por departamento con fuentes, fecha de disponibilidad, validación y estado de datos insuficientes; no fabricar informes para ocupar puestos.
- [ ] M-06 · P1/P0 para una cartera multiactivo — Evaluar correlaciones, concentración, divisas y riesgo agregado entre estrategias/mercados. Terminado con límites de cartera y pruebas de episodios adversos; varios símbolos no garantizan diversificación.

## 5. Investigación, noticias, reels y propuestas

- [ ] I-01 · P1 — Completar el acceso utilizable a contenido social: búsqueda pública, enlaces aportados o conectores autorizados. Terminado por plataforma con prueba documentada de qué se puede leer/ver; conservar estados de acceso bloqueado.
- [ ] I-02 · P1 — Guardar evidencia de revisión de cada vídeo: URL/archivo, fecha, transcripción con incertidumbres, tiempos relevantes, qué se observa y qué solo afirma el autor. Terminado cuando la propuesta sea trazable y no dependa de un título o miniatura. PARCIAL 2026-09-30 · video-review-2: lote de seis MP4 revisado con transcripción completa automática y muestreo visual; cuatro imágenes son miniaturas. Evidencia: video-review/update-2026-09-30/REVISION_Y_PLAN.md. Implementación de propuestas pendiente.
- [ ] I-03 · P1 — Convertir las ideas aceptadas en especificaciones y código revisado con pruebas. Terminado cuando haya correspondencia verificable entre la fuente, las reglas y el experimento; no ejecutar código de contenido externo automáticamente.
- [ ] I-04 · P1/P0 si influye en señales — Ampliar noticias a fuentes pertinentes para oro y demás instrumentos, calendario de eventos, deduplicación y disponibilidad temporal. Terminado con fuentes y cobertura verificadas; la consulta cada cinco minutos no equivale a tiempo real garantizado.
- [ ] I-05 · P1/P0 si influye en señales — Evaluar un modelo de contexto/sentimiento antes de incorporarlo a decisiones. Terminado con conjunto de evaluación, idiomas, incertidumbre, comparación con referencia y prevención de información futura; el recuento léxico de titulares actual no cumple esto.
- [ ] I-06 · P1 — Verificar varias ejecuciones reales de la automatización social y completar importación de `research-inbox` si la oficina estuvo apagada. Terminado sin duplicados, con reanudación y bloqueos visibles; crear el horario no acredita que las búsquedas hayan funcionado.
- [ ] I-07 · P2 — Recuperar los originales de SYEQ2299 y TKKD8594 si el usuario los conserva. Terminado con revisión documentada; las miniaturas actuales no contienen audio/vídeo. No bloquea las demás tareas.

## 6. Validación de estrategias y comité

- [x] V-01 · P0 — Reproducir cada experimento desde versión de código, datos, reglas, costes y configuración. Terminado con informe exportable que incluya operaciones, curva y decisiones; completar lo que no expone aún cada variante. Completado: 2026-09-30 · v0.22 · evidencia: `Mrfresh_Trading_Floor_v0.22/CONTINUIDAD/PRUEBAS_v022.md`; ZIP autónomo, seis pruebas nuevas y reproducción independiente de cuatro escenarios. Alcance: variantes del motor histórico actual; revisiones existentes conservadas, no recalculadas.
- [ ] V-02 · P0 — Implementar evaluación temporal independiente y walk-forward cuando el protocolo lo requiera. Terminado con recalibración solo en datos pasados y tratamiento de operaciones que cruzan ventanas; las tres subventanas actuales no son ese proceso. PARCIAL 2026-09-30 · v0.25: selección causal en desarrollo, cierre entre ventanas y diagnóstico 48 meses; 202 pruebas. Faltan campañas persistentes, datos independientes y aplicación completa de A-03. Evidencia: Mrfresh_Trading_Floor_v0.25/CONTINUIDAD/PRUEBAS_v025.md. AVANCE 2026-09-30 · v0.26: nuevo registro persistente de campañas/ensayos/errores y acceso final único transaccional. Falta independencia documentada, criterios A-03 completos y unificación con flujos heredados; ver CONTINUIDAD/PRUEBAS_v026.md.
- [ ] V-03 · P0 — Controlar selección múltiple y sobreajuste: registrar todos los ensayos, presupuesto de búsqueda y sensibilidad de parámetros. Terminado con aceptación definida antes de ver el resultado final y justificación de estabilidad. PARCIAL 2026-09-30 · v0.25: selección causal en desarrollo, cierre entre ventanas y diagnóstico 48 meses; 202 pruebas. Faltan campañas persistentes, datos independientes y aplicación completa de A-03. Evidencia: Mrfresh_Trading_Floor_v0.25/CONTINUIDAD/PRUEBAS_v025.md. AVANCE 2026-09-30 · v0.26: nuevo registro persistente de campañas/ensayos/errores y acceso final único transaccional. Falta independencia documentada, criterios A-03 completos y unificación con flujos heredados; ver CONTINUIDAD/PRUEBAS_v026.md.
- [ ] V-04 · P0 — Someter el modelo a spreads/deslizamientos adversos, gaps, latencia y ausencia de liquidez según el mercado. Terminado con rechazo si incumple límites y análisis de supuestos no observables en barras.
- [ ] V-05 · P1 — Mejorar el remuestreo de robustez cuando corresponda, incluyendo dependencia temporal y dimensionamiento. Terminado con método, límites y reproducción documentados; el bootstrap de PnL fijo actual sigue siendo solo diagnóstico.
- [ ] V-06 · P0 — Calibrar y justificar los criterios del comité para el alcance elegido. Terminado con suficientes evidencias, razones de rechazo y revisión humana del informe; beneficio positivo y 167 tests del software no bastan.
- [ ] V-07 · P0 — Enlazar una versión aprobada para PAPER con el ejecutor y bloquear versiones no aprobadas/retiradas. Terminado con trazabilidad propuesta → versión → decisión → riesgo → orden → resultado; la aprobación del catálogo actual es metadato.
- [ ] V-08 · P0 — Definir suspensión y reevaluación por deterioro, cambio de datos, reglas, costes o proveedor. Terminado con pruebas que retiren permisos y exijan evidencia nueva sin borrar resultados anteriores.

## 7. Decisiones y PAPER con datos actuales

- [ ] P-01 · P0 — Definir y validar research → señal/voto → Council → Riesgo → intención de orden. Terminado con política versionada, abstención ante datos insuficientes y confianza justificada si se usa; `research_bridge.py` sigue en `NOT_CONFIGURED`.
- [ ] P-02 · P0 — Unificar contratos de estrategia, reloj, instrumento y cuentas entre catálogo, replay y ejecución PAPER sin mezclar saldos. Terminado con pruebas de extremo a extremo y separación histórica/demo/actual.
- [ ] P-03 · P0 — Implementar PAPER continuo con datos actuales y simulación de fills/costes apropiada. Terminado con posiciones, órdenes, cierres, PnL y estado persistentes; no con precios introducidos manualmente ni solo replay.
- [ ] P-04 · P0 — Ejecutar la observación PAPER prevista en A-03 y contrastar señales, fills y costes esperados/observados. Terminado con informe y muestra suficiente conforme al protocolo; no marcar por alcanzar una fecha sin evidencia.
- [ ] P-05 · P0 — Probar interrupciones, reinicios, rechazos, órdenes parciales, eventos duplicados y órdenes de resultado incierto. Terminado sin duplicar exposición ni perder conciliación, y con bloqueo ante estados desconocidos.
- [ ] P-06 · P1 — Extender la memoria existente para comparar utilidad de señales/versiones y resultados por mercado. Terminado con atribución y propuestas de mejora revisables; no autoaprendizaje que cambie estrategias en real sin validación.

## 8. Bróker, protección operativa y Tradesyncer

- [ ] E-01 · P0 — Implementar adaptador del proveedor elegido y probarlo en entorno de prueba cuando exista. Terminado con autenticación, consulta de cuenta/instrumentos y ciclo de órdenes, cancelación y consulta de estado documentados.
- [ ] E-02 · P0 — Gestionar credenciales fuera del código, informes, registros y ZIP, con permisos mínimos y procedimiento de rotación. Terminado con verificación de ausencia de secretos en artefactos y sin permisos de retirada innecesarios.
- [ ] E-03 · P0 — Conciliar saldo, posiciones, órdenes y ejecuciones con el proveedor al arrancar y durante operación. Terminado con detección de discrepancias/órdenes manuales y bloqueo hasta resolución; el registro interno no sustituye al del bróker.
- [ ] E-04 · P0 — Aplicar límites antes de enviar órdenes: tamaño, exposición agregada, pérdidas, margen, frecuencia, spread, datos obsoletos y horario. Terminado con pruebas de veto y validación de redondeo/lotes del instrumento.
- [ ] E-05 · P0 — Completar parada de emergencia y política ante pérdida de conexión, órdenes sin confirmación o falta de protección. Terminado con pruebas de bloqueo de entradas, tratamiento de pendientes y protección/cierre según política aprobada; distinguir parar de liquidar.
- [ ] E-06 · P1/P0 si se usa copia — Verificar soporte oficial vigente y forma de integración de Tradesyncer con las cuentas elegidas. Terminado con configuración documentada y pruebas; la exportación actual es una referencia manual, no un conector importable.
- [ ] E-07 · P1/P0 si se usa copia — Probar líder/seguidoras, ratios, contratos micro/estándar cuando aplique, deslizamientos, duplicados, desconexiones y cierre sincronizado. Terminado con límites y conciliación independientes por cuenta, incluida desincronización parcial.
- [ ] E-08 · P1/P0 si se usan cuentas de fondeo — Registrar y comprobar las reglas actuales de cada cuenta/firma y su compatibilidad con automatización/copia. Terminado con veto por regla y registro de cambios; las reglas hipotéticas de la demo no valen como verificación. PARCIAL 2026-09-30 · video-review-2: For Traders prohíbe operación autónoma/copia entrante externa; FTMO Futures permite automatización condicionada. Estudio preliminar oficial en nuevo informe de vídeos, sin reglas implementadas ni cuenta comprobada.
- [ ] E-09 · P1 — Diseñar tesorería y seguimiento de capital/comisiones/resultados entre cuentas. Terminado con conciliación e informes; no automatizar depósitos o retiradas como parte implícita de este plan.

## 9. Operación mantenible y oficina fiel al estado

- [ ] S-01 · P0 — Definir arranque, apagado y recuperación del servicio previsto, disponibilidad del equipo y reloj correcto. Terminado con reinicio probado y versión/puerto únicos identificables para producción.
- [ ] S-02 · P1/P0 si n8n supervisa producción — Actualizar el flujo n8n desde v0.17 al servicio vigente y añadir comprobaciones de salud, reintentos limitados e idempotencia. Terminado con fallos inducidos y recuperación registrada; el motor conserva decisiones y límites.
- [ ] S-03 · P0 — Añadir supervisión y avisos de datos detenidos, órdenes inciertas, límites y discrepancias. Terminado con canal/destinatario autorizado, prueba de entrega y control de duplicados; no asumir que un panel abierto sustituye una alerta.
- [ ] S-04 · P0 — Probar restauración y recuperación de estado operativo desde respaldo, con protección de información de cuentas. Terminado con simulacro y conciliación posterior; conservar el respaldo verificado existente.
- [ ] S-05 · P0 — Revisar exposición de red, autenticación, permisos y dependencias de la instalación prevista. Terminado con pruebas acordes al despliegue; el servidor local no debe publicarse sin controles adicionales.
- [ ] S-06 · P0 — Preparar procedimiento de incidencias y vuelta a la versión anterior, con trazabilidad completa de decisiones y cambios. Terminado con simulacro y sin duplicar órdenes al recuperar.
- [ ] S-07 · P1 — Conectar las salas a estados verificables de investigación, cola, comité, PAPER actual y cuentas, con origen/fecha/error visibles. Terminado cuando cada personaje/indicador explique qué representa y no sugiera operativa inexistente.
- [ ] S-08 · P2 — Mejorar realismo, animaciones, distribución y accesibilidad sin afectar al motor. Terminado con revisión visual y controles para reducir movimiento. No es requisito de rentabilidad ni del primer piloto.

## 10. Puerta final de activación real

- [ ] R-01 · P0 — Reunir expediente del alcance elegido con A, D, V, P, E y S aplicables completados, y ORO/M si corresponde. Terminado con evidencia y explicación de cada exclusión; ninguna tarea aplicable se omite por presión de tiempo.
- [ ] R-02 · P0 — Revisar riesgos/limitaciones, resultados PAPER, condiciones actuales del proveedor y procedimiento de emergencia. Terminado con decisión humana registrada: aprobar, aplazar o rechazar; el comité no certifica fiabilidad futura.
- [ ] R-03 · P0 — Obtener autorización concreta del usuario para activar: cuenta, versión de estrategia, instrumento, capital/límites y alcance temporal. Terminado cuando quede registrada. No solicitar claves por chat ni interpretar permisos generales como esta autorización.
- [ ] R-04 · P0 — Habilitar únicamente el piloto autorizado con supervisión y conciliación. Terminado con verificación de ejecución y protección reales según el procedimiento; esta lista NO ordena enviar una operación ahora.
- [ ] R-05 · P0 para ampliar — Evaluar el piloto contra los criterios previos y decidir mantener, parar o ampliar. Terminado con informe; cualquier aumento de capital, nuevo instrumento/estrategia o cuenta requiere evaluación y autorización de su nuevo alcance.

## Fiscalidad y viabilidad económica añadidas por el usuario

- [ ] F-01 · P0 antes de constituir entidad — Comparar operativa personal y eventual LLC con asesor fiscal España/EEUU: clasificación, dirección efectiva, tributación, declaraciones y costes. Terminado con análisis aplicable al caso y ahorro neto justificado; no abrir LLC por una promesa de ahorro.
- [ ] F-02 · P0 antes de arriesgar los 50 EUR — Validar dimensionamiento con costes y mínimos reales, capital prescindible y límites expresos; simular también reglas/coste total de la firma de fondeo identificada. Terminado con informe de viable/no viable y sin usar el objetivo 50→250 como supuesto de rentabilidad. PARCIAL 2026-09-30 · v0.23: simulador aislado de tamaño/costes/mínimos, reserva y bloqueo en historial; evidencia CONTINUIDAD/PRUEBAS_v023.md (185 pruebas). No conectado al ejecutor ni tarifas reales, no prueba estrategia/fondeo; sigue abierto. PARCIAL adicional 2026-09-30 · video-review-2: coste posterior de For Traders y suscripciones FTMO Futures fuera del presupuesto actual según condiciones publicadas; no comprar para este alcance. Falta proveedor viable y tarifas de operativa propias.

## Orden de trabajo recomendado al retomar

1. A-01/A-03: definir alcance y protocolo. Preparar ORO-01 como estudio comparativo y D-01 como ficha de instrumento; no es necesario elegir capital para avanzar en investigación.
2. D-02 a D-05 y estudios del mercado elegido: datos y simulación fiel. Conservar otras líneas en investigación.
3. V-01 a V-08 y P-01/P-02: validar reglas y conectar la estrategia aprobada al circuito.
4. D-06 y P-03 a P-05: PAPER con datos actuales y pruebas de fallos.
5. E y S aplicables: proveedor, conciliación, límites y operación. Se puede desarrollar su infraestructura en paralelo con PAPER, manteniendo real bloqueado.
6. R-01 a R-04: expediente, revisión y activación concreta. R-05 antes de ampliar.

Las líneas I, M, n8n y oficina pueden avanzar sin bloquear este camino salvo que el piloto dependa de ellas. No declarar terminado el proyecto completo por completar solo el primer piloto.

## Decisiones aún no tomadas

- Primer instrumento y vehículo, incluido qué forma de exposición al oro estudiar primero.
- Bróker/proveedor, cuenta propia o de fondeo y necesidad real de Tradesyncer en el primer piloto.
- Capital, límites, temporalidad, horario y criterios de muestra/aceptación.
- Fuentes de datos autorizadas, costes de servicios si fueran necesarios y canal de avisos.
- Un comité con agentes IA independientes, si se desea más adelante: no está implementado y no sustituiría validación ni revisión humana.

No hace falta preguntar todo de golpe: resolver cada decisión cuando bloquee el trabajo correspondiente, explicando alternativas y evidencia.

## Bitácora de continuidad

| Fecha | IDs | Cambio y evidencia | Siguiente acción |
|---|---|---|---|
| 2026-09-30 | BASE-01 a BASE-12 | Lista creada a partir de continuidad v0.21, revisión de vídeos, contrato PAPER y estado de Tradesyncer. No se ejecutaron nuevas pruebas ni se activó real para redactar este informe. | A-01/A-03 y ORO-01: delimitar primer piloto y estudio del oro; preparar ficha D-01. |

| 2026-09-30 | A-03 completado; A-01, ORO-01 y D-01 parciales | Protocolo previo v1 congelado, comparación oficial de vehículos de oro y plantilla no ejecutable. Aplicación v0.21 sin modificar; no se realizaron backtests nuevos. | Recoger prioridad de mercado; concretar vehículo/proveedor y fechas de estudio antes de D-02. |

| 2026-09-30 | V-01 completado | v0.22: evidencia autónoma por variante, métricas contrastadas, reproducción offline y descarga verificada; 173 pruebas. | A-01/A-04 y D-02/D-03 o implementar V-02; no activar real. |

| 2026-09-30 | A-01/A-02 parciales; F-01/F-02 nuevos | España, BTC primero, objetivo multiactivo, 50 EUR disponibles y aspiración de fondeo. Fiscalidad consultada en fuentes oficiales; ninguna cuenta o pérdida autorizada. | Identificar firma y pérdida máxima aceptada; evaluar mínimos/costes con 50 EUR en simulación. |

| 2026-09-30 | A-02 parcial actualizado | Usuario confirma 50 EUR como presupuesto completo disponible y 5 EUR de pérdida total; corregida equivalencia a 10%. No es límite por operación ni permiso de operar. | Esperar aviso de nuevos vídeos; estudiar firma y completar límites/viabilidad antes de real. |

| 2026-09-30 | A-02/F-02 parciales | v0.23 simulador aislado 50 EUR/5 EUR con costes y mínimos; 185 pruebas y navegador. Sin órdenes ni verificación de proveedor. | Vídeos/firma, elegir proveedor, acordar límites restantes y consolidar servicios. |

| 2026-09-30 | A-02 parcial | Usuario indica hasta 1% por operación: interpretación de riesgo de pérdida con costes, 0,50 EUR sobre 50 EUR; total 5 EUR conservado. Registro documental, sin cambio de motor. | Acordar base variable/fija e implementar límite individual y agregado en nueva copia. |

| 2026-09-30 | A-02/F-02 parciales, subtarea 1% implementada | v0.24 impone límite individual con costes, sin superar 0,50 EUR y decreciente con capital; 190 pruebas y navegador. No cierra todos los controles pendientes. | Proveedor/fondeo, restantes límites e integración; consolidación de servicios. |

## Referencias internas

- `Mrfresh_Trading_Floor_v0.21/CONTINUIDAD/PRUEBAS_v021.md`: alcance real y límites actuales.
- `Mrfresh_Trading_Floor_v0.21/CONTINUIDAD/PROGRESO_ACTUAL.json`: estado publicado de la entrega.
- `Mrfresh_Trading_Floor_v0.21/CONTINUIDAD/ESTADO_PROYECTO.md`: historia acumulada de entregas.
- `Mrfresh_Trading_Floor_v0.21/CONTINUIDAD/API_EXECUTION.md`: contrato interno PAPER original.
- `Mrfresh_Trading_Floor_v0.21/CONTINUIDAD/TRADESYNCER_FUENTES.md`: alcance de la revisión anterior; verificar vigencia al integrar.
- `video-review/REVISION_Y_PLAN.md`: material disponible, limitaciones e ideas.
- `n8n-local/LEEME.md`: instalación separada; secretos y estado privado fuera de los ZIP del proyecto.

Todos estos caminos parten del mismo espacio de trabajo que este archivo. Si el proyecto se traslada, mantener juntos el informe y el contexto, y actualizar las rutas. No tomar las notas históricas de «pendiente» como actuales si este registro y su evidencia ya acreditan su resolución.

## Nuevo lote de vídeos — 2026-09-30

- [x] VID-REV-01 · P1 — Revisión documental de seis vídeos completos del nuevo lote. Completado: 2026-09-30 · video-review-2, producto v0.24 sin cambios · evidencia: `video-review/update-2026-09-30/REVISION_Y_PLAN.md`, inventario, seis transcripciones y nueve hojas de contacto. Muestreo visual; cuatro miniaturas no equivalen a sus contenidos completos.
- [ ] VID-VAL-01 · P0 — Aplicar separación causal y tratamiento de eventos solapados al evaluar estrategias; completar V-02/V-03, sin confundir pruebas del método con validación de rentabilidad. PARCIAL 2026-09-30 · v0.25: selección causal en desarrollo, cierre entre ventanas y diagnóstico 48 meses; 202 pruebas. Faltan campañas persistentes, datos independientes y aplicación completa de A-03. Evidencia: Mrfresh_Trading_Floor_v0.25/CONTINUIDAD/PRUEBAS_v025.md. AVANCE 2026-09-30 · v0.26: nuevo registro persistente de campañas/ensayos/errores y acceso final único transaccional. Falta independencia documentada, criterios A-03 completos y unificación con flujos heredados; ver CONTINUIDAD/PRUEBAS_v026.md.
- [ ] VID-NAS-01 · P1 — Especificación congelada y datos propios para la hipótesis Nasdaq del vídeo V01; completar dependencias D/M/I antes de probarla.
- [ ] VID-SPEC-01 · P1 — Fichas de reglas y trazabilidad fuente/código/pruebas; enlaza I-03.
- [ ] VID-RISK-01 · P0 — Enlace aprobación PAPER, veto independiente de riesgo y estado verificable en oficina; enlaza V-07/P-02/E/S-07.
- [ ] VID-EXT-01 · P2 — Auditar un componente concreto útil de Vibe-Trading antes de incorporar dependencias.
- [ ] VID-CALC-01 · P2 — Revisar fórmulas de calculadora Fase 1; acceso actual fallido (timeout/403).
- [ ] VID-IMG-01 · P2 — Revisar contenidos completos de las cuatro miniaturas cuando estén disponibles; no bloquea avances.

| Fecha | IDs | Cambio y evidencia | Siguiente acción |
|---|---|---|---|
| 2026-09-30 | VID-REV-01 completado; I-02/E-08/F-02 parciales | Informe video-review-2, seis vídeos y condiciones oficiales de fondeo; sin cambios de producto ni compras. | V-02/V-03: evaluación causal; conservar Nasdaq como hipótesis pendiente de reglas y datos. |

- [x] V-02A · P0 — Infraestructura de comprobación expansiva en desarrollo, con selección solo sobre prefijo pasado, límites de ventanas y diagnóstico de calendario insuficiente. Completado: 2026-09-30 · v0.25 · evidencia: `Mrfresh_Trading_Floor_v0.25/CONTINUIDAD/PRUEBAS_v025.md`, doce pruebas nuevas y navegador. No cierra V-02 ni valida una estrategia.

| Fecha | IDs | Cambio y evidencia | Siguiente acción |
|---|---|---|---|
| 2026-09-30 | V-02A completado; V-02/V-03/VID-VAL-01 parciales | v0.25: motor auxiliar causal y pantalla de insuficiencia, 202 pruebas, respaldo verificado. | Campañas persistentes con control de acceso y presupuesto; datos independientes, validación/final y comité A-03. |

- [x] V-03A · P0 — Registro persistente del nuevo flujo de campañas, máximo12 configuraciones fijadas, ensayos y fallos conservados, finalista congelada y acceso final único ante concurrencia/fallo/reinicio. Completado:2026-09-30 · v0.26 · evidencia:`Mrfresh_Trading_Floor_v0.26/CONTINUIDAD/PRUEBAS_v026.md`,14 pruebas nuevas y navegador. Alcance dentro de esta base; no certifica independencia ni cierra V-03.

| Fecha | IDs | Cambio y evidencia | Siguiente acción |
|---|---|---|---|
| 2026-09-30 | V-03A completado; V-02/V-03/VID-VAL-01 parciales | v0.26 campañas persistentes,216 pruebas, campaña BTC insuficiente sin ensayos, respaldo verificado. | Procedencia/uso previo de datos, instrumento y costes; completar criterios A-03 antes de aprobar estrategias. |

- [x] D-02-BTC-01 · P0 — Adquirir y auditar48 archivos mensuales BTCUSDT spot1h (2022-09 a2026-08), preservar originales/checksums y comparar solapamiento. Completado:2026-09-30 · v0.27 · evidencia:`Mrfresh_Trading_Floor_v0.27/CONTINUIDAD/PRUEBAS_v027.md`;48 checksums,35.063 velas y una hora ausente documentada. No cierra D-03/D-05 ni habilita automáticamente backtest.

| Fecha | IDs | Cambio y evidencia | Siguiente acción |
|---|---|---|---|
| 2026-09-30 | D-02-BTC-01 completado; D-02/D-05 parciales | v0.27 adquisición48 meses,222 pruebas y fuente original preservada; hueco oficial1h y último año reutilizado. | Política D-05 y datos independientes; preparar oro con producto/fuente definidos. |

- [x] D-05-BTC-01 · P0 — Política conservadora de interrupciones para diagnóstico histórico BTC, sin fills inventados y con calentamiento causal. Completado:2026-09-30 · v0.28 · evidencia:`Mrfresh_Trading_Floor_v0.28/CONTINUIDAD/PRUEBAS_v028.md`,8 pruebas nuevas,4 diagnósticos de desarrollo y navegador. No cierra D-05 general ni aprueba estrategias.

| Fecha | IDs | Cambio y evidencia | Siguiente acción |
|---|---|---|---|
| 2026-09-30 | D-05-BTC-01 completado; D-05 parcial | v0.28 detiene tendencia por exposición incierta en hueco; otras3 completan diagnóstico,230 pruebas, respaldo verificado. | Integrar política en campañas y criterios; datos independientes, próximo mercado oro. |

- [x] D-05-BTC-02 · P0 — Integrar diagnóstico de interrupciones en campañas y bloquear avance por exposición sin resolver. Completado:2026-09-30 · v0.29 · evidencia:`Mrfresh_Trading_Floor_v0.29/CONTINUIDAD/PRUEBAS_v029.md`,6 pruebas nuevas, HTTP y navegador. Se conserva protocolo A-03; todas las campañas GAP_DIAGNOSTIC_V1 tienen final bloqueado.

| Fecha | IDs | Cambio y evidencia | Siguiente acción |
|---|---|---|---|
| 2026-09-30 | D-05-BTC-02 completado; D-05 parcial | v0.29 integración persistente,4 diagnósticos repetidos identificados,236 pruebas, respaldo verificado. | Estudio de oro con vehículo/fuente definidos; independencia de datos y criterios A-03. |


- [x] ORO-FUENTE-01 · P1 — Comprobar fuente gratuita de oro y adquirir/auditar muestra BID/ASK. Completado: 2026-10-01 · oro-piloto-1, producto v0.29 conservado · evidencia: `estudios/oro-piloto-1/LEEME.md`, dos originales, `audit.json` y `VERIFICACION.md`. 113 registros por cara; siete ausencias compatibles con horario publicado, sin relleno. No cierra ORO-01/02 ni valida estrategias.

| Fecha | IDs | Cambio y evidencia | Siguiente acción |
|---|---|---|---|
| 2026-10-01 | ORO-FUENTE-01 completado; ORO-02 parcial | Descarga gratuita XAU/USD, muestra de cinco días y auditoría reproducible; cuatro controles negativos. Entrega documental oro-piloto-1. | Completar ficha/calendario, fijar periodos independientes y ampliar histórico antes de backtests. |


- [x] ORO-CAL-BASE-01 · P1 — Auditor de calendario con intervalos UTC y estados conservadores para huecos/sesiones parciales. Completado: 2026-10-01 · oro-piloto-2 · evidencia: `estudios/oro-piloto-2/LEEME.md`, ocho pruebas y `sample_calendar_report.json`. No equivale a calendario histórico verificado ni cierra D-05/ORO-02.

| Fecha | IDs | Cambio y evidencia | Siguiente acción |
|---|---|---|---|
| 2026-10-01 | ORO-CAL-BASE-01 terminado; D-01/D-03/ORO-02 parciales | Ficha de referencia sin configuración de cuenta, auditor probado y plan de fechas 24/12/12 meses congelado. Producto v0.29 intacto. | Verificar calendario de septiembre 2022 y descargar ese primer bloque BID/ASK de desarrollo; final aún sin descargar. |


- [x] ORO-DATOS-202209 · P1 — Adquirir y auditar inicialmente septiembre 2022 XAU/USD BID/ASK. Completado: 2026-10-01 · oro-piloto-3 · evidencia: `estudios/oro-piloto-3/LEEME.md`, originales, hashes, auditorías y 12 comprobaciones superadas. 502 filas por cara; calendario histórico sin certificar, dos ausencias por resolver el 5 septiembre. No cierra ORO-02 ni habilita simulación.

| Fecha | IDs | Cambio y evidencia | Siguiente acción |
|---|---|---|---|
| 2026-10-01 | ORO-DATOS-202209 terminado; ORO-02/D-05 parciales | Primer mes de desarrollo descargado, 502 BID+502 ASK; 216 ausencias compatibles y2 no explicadas por horario regular. No relleno ni backtest. | Resolver aviso histórico 5 septiembre; continuar octubre2022 y revisar transición horaria, final reservado sin descargar. |


- [x] ORO-DATOS-202210 · P1 — Adquirir/auditar octubre2022 XAU/USD BID/ASK. Completado:2026-10-01 · oro-piloto-4 · evidencia:`estudios/oro-piloto-4/LEEME.md`, originales/hashes y12 comprobaciones.485filas por cara;259ausencias compatibles con horario provisional. Calendario no certificado; no cierra ORO-02/D-05.

| Fecha | IDs | Cambio y evidencia | Siguiente acción |
|---|---|---|---|
| 2026-10-01 | ORO-DATOS-202210 terminado; ORO-02 parcial | Octubre adquirido sin huecos adicionales respecto del horario provisional;987filas por cara acumuladas septiembre/octubre. | Noviembre2022 y cambio estacional; resolver aviso5septiembre. Final sin descargar. |


- [x] ORO-DATOS-202211 · P1 — Adquirir/auditar noviembre2022 XAU/USD BID/ASK. Completado:2026-10-01 · oro-piloto-5 · evidencia:`estudios/oro-piloto-5/LEEME.md`, originales/hashes y12comprobaciones.500filas por cara; cambio6nov documentado. Cinco ausencias24/25nov por resolver. No cierra ORO-02/D-05.

| Fecha | IDs | Cambio y evidencia | Siguiente acción |
|---|---|---|---|
| 2026-10-01 | ORO-DATOS-202211 terminado; ORO-02/D-05 parciales | Noviembre:500BID+500ASK, aviso oficial DST6nov;215ausencias compatibles+5pendientes. Acumulado1487por cara. | Diciembre2022 y cierres navideños; resolver avisos24/25nov y5sept. Final sin descargar. |

## Calendario de entrega — 2026-10-01
Ver PLAN_OCTUBRE_2026.md y ESTADO_OCTUBRE_2026.json. Meta de octubre: versión integrada de investigación/PAPER, real bloqueado mientras falten requisitos. Primera acción OCT-01 (S-01/S-04/P-02). Las fechas no cambian criterios ni completan casillas. El protocolo mantiene 90 días y 30 cierres de PAPER calificable antes de revisión real.

## OCT-01 — avance v0.30 — 2026-10-01
- [x] S-01-ARRANQUE · Lanzador único de v0.30, identidad y rechazo de duplicados; 241 pruebas. Evidencia: Mrfresh_Trading_Floor_v0.30/CONTINUIDAD/PRUEBAS_v030.md.
- [x] S-04-RESTAURACION-V030 · Respaldo con hashes, restauración en carpeta nueva y SQLite verificado; arranque de copia restaurada probado.
S-01/S-04/P-02 globales siguen parciales: falta conciliar historiales entre servicios y validar recuperación de la cadena integrada. Siguiente: conciliación antes de cambiar n8n/lectores o apagar versiones antiguas.


## Revisión de continuidad — 2026-10-02 — v0.30
- [x] OCT-01-AUDITORIA-20261002 · Comparar copia OpenCode y bases heredadas: 522 archivos idénticos, 34 bases íntegras, 108 tablas comparadas y 5 diferencias identificadas. Evidencia: estudios/conciliacion-20261002/audit.json e INFORME.md. Solo auditoría; OCT-01 global sigue abierto.
- [x] VIDEO-20261002-REVISION · Revisar tres vídeos nuevos, identificar NVIDIA/FinZon y documentar propuestas. Evidencia: video-review/update-2026-10-02/INFORME.md e inventory.json. v0.30 sin cambios.
- [x] FINZON-LECTURA · 2026-10-02 · base v0.30: OAuth confirmado, configuración persistida y 9 herramientas de lectura verificadas. Evidencia: video-review/update-2026-10-02/finzon_readonly_catalog.json. Sin trading:execute, trading:propose ni agents:manage. Integración al motor pendiente.

| Fecha | IDs | Evidencia / avance | Siguiente acción |
|---|---|---|---|
| 2026-10-02 | OCT-01 parcial; auditoría terminada | estudios/conciliacion-20261002; propuesta v21 ausente y diferencias RSS | Importación con procedencia/idempotencia en nueva copia antes de redirigir lectores. FinZon pendiente de consentimiento de lectura. |

| 2026-10-02 | FINZON-LECTURA terminado | OAuth y catálogo filtrado verificados; conexión guardada | Cargar herramientas en siguiente sesión; adaptador al producto pendiente. OCT-01 conserva prioridad. |


## Integración FinZon — 2026-10-02 — v0.31
- [x] FINZON-MRFRESH-CONTEXTO · Adaptador público aislado, pantalla, caché con procedencia/caducidad y actualización manual; cuatro catálogos y una observación BTC recibidos. Evidencia: v0.31/CONTINUIDAD/PRUEBAS_v031.md y data/finzon/context.json. No feed operativo ni integración de cartera privada.
- [x] FINZON-ESTUDIO-INICIAL · Viabilidad inicial y herramientas estudiadas; informe v0.31/CONTINUIDAD/ESTUDIO_FINZON_20261002.md. Cartera real NO validada.
- [x] CONTINUIDAD-RECARGA · Comprobación de recarga obligatoria al finalizar cada turno registrada en AGENTS.md.
- [ ] FINZON-DISPONIBILIDAD · Resolver cuota/plan sin comprometer fondos; seis llamadas de prueba agotadas. Noticias y actualizaciones bloqueadas por proveedor.
- [ ] FINZON-CARTERA · Verificar control/recuperación de claves, autorización aplicable, costes completos, instrumento y retirada antes de evaluación real.

| Fecha | IDs | Cambio y evidencia | Siguiente acción |
|---|---|---|---|
| 2026-10-02 | FINZON-MRFRESH-CONTEXTO e informe terminados | v0.31,247 pruebas; parcial por cuota, datos externos aislados | OCT-01: conciliar dos propuestas actuales de v0.21 y RSS; servicios antiguos conservados. |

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

## 2026-10-03 — conexión directa FinZon verificada
Conector disponible en esta sesión: contexto de cuenta responde hasAccess=true; permisos finzon:connect, account:read, market:read y trading:read. Búsqueda BTC devuelve PLAN_REQUIRED: 6/6 consultas gratuitas consumidas. Autenticación funcional, datos de mercado restringidos por proveedor. No ampliar permisos, depositar ni operar. No guardar identificadores de cuenta/cartera en Git. Recarga necesaria: no; se resuelve la antigua limitación de catálogo ausente. Siguiente del proyecto: revisión UI/continuación OCT-02; FinZon no bloquea fuentes públicas existentes.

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


## 2026-10-04 — Incubadora de cinco años (v0.40 desarrollo)

Nueva prioridad del usuario: estudios BTC/oro/Nasdaq/S&P y cinco años por estrategia. Binance y/o FinZon son preferencias recibidas; ya no hay una pregunta sin respuesta sobre preferencias, pero cuenta/producto/condiciones siguen sin verificar. Fondeo/futuros se mantienen posteriores, sin promesa de convertir50EUR en250EUR.

- [x] INC-01 — Definir protocolo de60 meses con36 desarrollo,12 validación y12 finales, ocho trimestres de desarrollo y máximo12 configuraciones. Completado2026-10-04 · v0.40 desarrollo · estudios/PROTOCOLO_EVALUACION_v2.md y hash en MANIFIESTO_INCUBADORA_20261004.json. Implementación de todos los filtros pendiente; A-03 v1 se conserva como antecedente.
- [x] INC-02 — Adquirir y auditar los60 archivos mensuales BTC. Completado2026-10-04 · v0.40 desarrollo ·43.821 velas,60 checksums,48 archivos reutilizados,3horas ausentes; evidencia MANIFIESTO_INCUBADORA_20261004.json y manifiesto del dataset. Completa adquisición, no D-02/D-05 ni calidad/independencia.
- [x] INC-03 — Muestra inicial de ambos índices y auditoría estructural reproducible. Completado2026-10-04 · v0.40 desarrollo · desarrollo-codex/estudios/indices-piloto-1/AUDITORIA.json:500BID+500ASK por instrumento, sin incidencias estructurales;220horas ausentes por cara sin clasificar. No acredita calendario ni estudio de rentabilidad.
- [ ] INC-04 — Completar60 meses de oro y ambos índices con calendario, unidades y costes propios. PARCIAL: oro1487filas por cara, índices500por cara; no equivalen a histórico completo.
- [ ] INC-05 — Incubadora persistente integrada con campañas y todos los filtros de evaluación. PARCIAL: incubator.py valida entrada por instrumento/60meses/evidencia, mantiene bloqueos y nunca aprueba PAPER/real. Plan temporal y campañas ordinarias usan protocolo2; diagnóstico legado de48meses no califica.304pruebas correctas en48.863s; producto/pruebas_incubadora.log. Falta conectar entrada y evaluación multiactivo completa.
- [ ] INC-06 — Evaluar estrategias, revisión, PAPER actual y expediente real por instrumento. Sin estrategia aprobada ni activación.

Siguiente acción: PLAN_INCUBADORA_5_ANOS.md, resolver calendarios de Dukascopy y ampliar datos antes de adaptar simulación. Tres huecos BTC y final reutilizado siguen bloqueando calificación. Originales preservados, sin rellenar ni confundir CFD con futuros. Servicio8809 aún con proceso anterior; no ZIP ni cambios de Claude. Recarga necesaria de Codex: no.


## 2026-10-04 — Prioridad principal: incubadora y registro persistente

El usuario confirma que la incubadora es lo más importante ahora; priorizar INC-04/INC-05 sobre nuevas integraciones o decoración.
- [x] INC-05-REGISTRO — Registro de entrada persistente conectado al libro Campaigns con revisiones inmutables, hashes, reintentos idempotentes y protección contra actualizaciones concurrentes. Completado2026-10-04 · v0.40 desarrollo · desarrollo-codex/estudios/INCUBADORA_REGISTRO_20261004.md.311 pruebas correctas en50.430s; carga real local repetida conserva4estudios/4revisiones, tablas anteriores sin cambios e integridad SQLite correcta.
- [ ] INC-05 sigue PARCIAL: la entrada no crea una campaña ejecutable ni certifica evidencia declarada. Faltan adaptación multiactivo, filtros completos y lanzamiento controlado; no marcar incubadora terminada.

Evidencia: desarrollo-codex/estudios/INCUBADORA_ESTADO_20261004.json. BTC bloqueado por huecos/calendario/costes/modelo y final usado; oro/índices además sin60meses. Snapshot consistente previo guardado localmente. Próximo: resolver política causal de huecos BTC y calendario histórico de Dukascopy, ampliar datos y conectar evaluación con evidencia validada. Claude avanzó a6f18bc5, aún no revisado ni integrado. Servicio8809 sin reiniciar; sin endpoint/UI nueva, sin ZIP ni órdenes. Recarga necesaria de Codex: no.


## 2026-10-04 — Diagnóstico BTC de60 meses integrado

- [x] INC-05-HUECOS-DIAGNOSTICO — Política de cobertura60meses (36/12/12) integrada en campañas, lectura de cierres anticipados desde60ZIP verificados y corrección de vela parcial al final/entrada. Completado2026-10-04 · v0.40 desarrollo · desarrollo-codex/estudios/INCUBADORA_HUECOS_20261004.md;321pruebas correctas en51.219s.
- [x] INC-05-PRIMER-DIAGNOSTICO — Cuatro plantillas predefinidas ejecutadas solo en desarrollo: tendencia/ruptura/combinación INCOMPLETE por exposición incierta; reversión termina con -10,1033% bajo costes hipotéticos. Evidencia INCUBADORA_BTC_DIAGNOSTICO_20261004.json y cuatro intentos persistentes; inventario BTC revisión2 conserva bloqueo. Completado2026-10-04 · v0.40 desarrollo. No equivale a aceptación ni estudio completo de rentabilidad.

Datos:43.821velas,3horas ausentes y2velas con cierre anticipado. No se rellenan ni se declara calidad resuelta. INC-04/INC-05/INC-06 continúan abiertos; no se abrió validación/final ni se aprobó estrategia. Siguiente: investigar anomalías BTC y calendarios históricos de oro/índices; ampliar datos y filtros multiactivo. Servicio8809 no reiniciado, original conservado; sin UI/ZIP/órdenes. Recarga necesaria de Codex: no.
