# A-03 — Protocolo previo de evaluación, versión 2

Fecha de congelación: 2026-10-04. ID: MRFRESH-RESEARCH-GATE-2-60M. Alcance: nuevos estudios de estrategias direccionales sobre un instrumento, antes de inspeccionar resultados de selección. Sustituye v1 para campañas nuevas por petición del usuario de estudiar cinco años; conserva v1 y sus resultados. Implementación temporal parcial en rama codex/datos-v040; V/P siguen pendientes.

## 1. Registro antes del experimento

Guardar instrumento y proveedor, tipo de producto, temporalidad, reglas completas, costes, dimensionamiento, estrategia de referencia, versión de código, hash de datos y presupuesto de ensayos. Registrar todos los intentos, incluidos los fallidos. No contar stops o parámetros diferentes como evidencia independiente. Los resultados v0.14–v0.21 son antecedentes exploratorios; nunca convertir su histórico ya visto en una muestra nueva.

Presupuesto inicial: máximo 12 configuraciones por instrumento/campaña y una finalista, elegida antes de abrir la evaluación final. Es un límite operativo conservador del proyecto, no una corrección estadística suficiente contra sobreajuste. Nueva familia de reglas o aumento del presupuesto requiere nueva campaña y registro del cambio. No reutilizar la muestra final tras un rechazo para escoger otra finalista.

## 2. Periodos y separación temporal

Exigir al menos 60 meses consecutivos utilizables: los primeros 36 para desarrollo, los siguientes 12 para validación/selección y los últimos 12 para evaluación final. Si hay más historia, ampliar desarrollo conservando los dos últimos bloques de 12 meses. Fijar fechas exactas en el manifiesto antes de ver métricas. Si no hay historia suficiente: EVIDENCIA_INSUFICIENTE, sin acortar el protocolo para obtener un aprobado.

La evaluación final debe ser nueva para la selección de esta campaña; si los datos ya se usaron para modificar reglas, no sirve como confirmación independiente y hará falta otro periodo o datos futuros. Registrar acceso y uso anterior, además del hash. El calentamiento de indicadores solo utiliza barras anteriores. Los indicadores pueden usar historia pasada; no operaciones futuras ni revisiones de noticias desconocidas en su fecha.

Cada ventana arranca sin posición. Liquidar al final con sus costes y sin permitir que una operación de entrenamiento transfiera su resultado a validación. Identificar este reinicio como una simplificación. Las decisiones de barra cerrada se ejecutan como pronto en la siguiente oportunidad negociable. No suponer fills al precio que generó la señal.

Durante desarrollo se permite una comprobación expansiva: al menos 12 meses iniciales y ocho bloques siguientes de 3 meses, ampliando solo con pasado. No optimizar con el bloque que se evalúa. La evaluación final de 12 meses se divide además en cuatro trimestres solo para diagnosticar estabilidad, sin retocar después la estrategia.

## 3. Muestra mínima y justificación

Exigir al menos 100 operaciones cerradas en validación y 100 en evaluación final, con actividad en sus cuatro trimestres y un mínimo de 10 cierres por trimestre. Son suelos de investigación deliberados: 100 observaciones aún pueden ser muy imprecisas y operaciones correlacionadas aportan menos información. No constituyen prueba de significación ni garantía de fiabilidad.

Si la frecuencia de la estrategia no alcanza esos mínimos, declarar evidencia insuficiente. Un protocolo para estrategias lentas debe definirse por separado antes de evaluar, con periodos más largos y su propia justificación; no aumentar artificialmente las operaciones ni elegir otra temporalidad por el resultado obtenido.

Informar distribución de pérdidas, exposición, duración y concentración temporal. No sustituir estas observaciones por tasa de acierto o profit factor aislados. Un beneficio debido a una sola operación o un solo trimestre requiere investigación y no pasa automáticamente.

## 4. Costes y escenarios adversos

Escenario base: especificaciones y costes del proveedor elegido, spread bid/ask observado o una estimación documentada conservadora, comisiones en ambos lados, deslizamiento, conversión de divisa y financiación/roll cuando apliquen. Si falta un coste material, estado EVIDENCIA_INSUFICIENTE. No asumir cero ni usar comisiones BTC para oro.

Escenario adverso: mismo flujo y reglas, con spread y deslizamiento duplicados frente al modelo base, comisión completa y financiación/roll conservados. Los multiplicadores son pruebas de sensibilidad del proyecto, no estimaciones de un peor caso real. Si hay episodios observados más adversos, añadirlos; no sustituirlos por el multiplicador menor. Las tarifas ya incluidas en precios no se descuentan dos veces.

Modelar gaps al siguiente precio ejecutable y ambigüedad intrabar de manera conservadora. Si una barra no permite saber qué orden se ejecutó antes, documentar la política o exigir datos más finos. Stops no garantizan un precio de salida. Simular restricciones de lote/tick, calendario, margen y órdenes; sin esa adaptación el resultado es exploratorio.

## 5. Criterios previos para pasar a revisión PAPER actual

Todos son necesarios; ninguno autoriza dinero real:

1. Integridad, trazabilidad, independencia y mínimos de los apartados anteriores cumplidos.
2. Resultado neto positivo en validación y final, tanto base como adverso; costes completos, sin errores de cálculo ni bloqueo de riesgo.
3. Caída máxima de la curva marcada a mercado, incluidos costes y posiciones abiertas, no superior al 10% en cada escenario/ventana. Este 10% es un techo exploratorio heredado como política de investigación, no la pérdida que el usuario acepta en real. Si A-02 establece un techo menor, también debe cumplirse antes de cualquier activación.
4. Al menos tres de los cuatro trimestres finales con resultado neto positivo. Eliminar el mejor trimestre y, en otra comprobación, eliminar la mejor operación: el beneficio neto restante debe seguir siendo positivo. Registrar que esta prueba de concentración tampoco demuestra estabilidad futura.
5. Al menos dos configuraciones vecinas predefinidas durante desarrollo con resultado positivo y caída dentro del techo en validación. No escoger vecinos después de abrir la evaluación final. No abrir el final de las variantes descartadas para buscar una sustituta.
6. Comparar con no operar y con una referencia sencilla definida por instrumento antes de evaluar. Publicar diferencias de retorno, caída y exposición. No se exige batir el retorno de comprar y mantener ignorando sus riesgos; explicar el propósito de la estrategia y rechazar si no hay beneficio neto frente a no operar.
7. Revisión humana del informe completo, limitaciones y discrepancias. El comité programado registra por separado datos/método, riesgo y evidencia; si falta información su dictamen es insuficiente, no aprobado por ausencia de fallos.

Estos son filtros exploratorios establecidos por criterio de ingeniería; no se presentan como umbrales científicamente validados. A-03 define el protocolo; V-06 debe evaluar su utilidad y límites. Una estrategia puede superar estos filtros y perder después.

## 6. PAPER con datos actuales

Antes de real: al menos 90 días naturales de observación y 30 operaciones cerradas, lo que tarde más, con conciliación diaria y costes modelados completos. Es un mínimo operativo para observar ejecución, no una muestra suficiente por sí sola para demostrar ventaja estadística. Si aparecen nuevas condiciones de mercado o costes no representados, ampliar observación e investigar.

Debe cumplir los límites acordados en A-02, no tener incidentes operativos críticos pendientes, y explicar diferencias entre señales/fills esperados y observados. Sin límites acordados no hay aprobación real. Un incidente crítico, una discrepancia de posiciones o datos obsoletos exige bloquear nuevas entradas hasta resolverlo. Cambios materiales de estrategia obligan a una nueva versión y evaluación; no mezclar resultados previos y posteriores para alcanzar mínimos.

## 7. Dictámenes y congelación

- EVIDENCIA_INSUFICIENTE: faltan datos, costes, independencia, muestra, adaptación o límites aplicables. No se sustituye por aprobado.
- RECHAZADA: evidencia evaluable incumple un criterio. Conservar resultados y motivo.
- LISTA_REVISION_PAPER: filtros históricos satisfechos; todavía falta revisión y PAPER actual.
- EXPEDIENTE_PARA_REVISION_REAL: PAPER y requisitos aplicables documentados; aún requiere R-01/R-02/R-03 y verificación del proveedor. Este protocolo nunca habilita órdenes.

Congelar el archivo mediante su SHA256 en `MANIFIESTO_INCUBADORA_20261004.json`. Cambios posteriores requieren v3 con motivo y alcance. No aplicar retrospectivamente un umbral relajado a una finalista fallida. El manifiesto de cada estudio añadirá fechas, instrumento y datos sin alterar los criterios. Si el instrumento necesita otro diseño, registrar un nuevo protocolo antes de ver sus resultados.

Estado: definición documental y plan temporal 36/12/12 implementados; entrada conservadora de cuatro instrumentos registrada. No se ha ejecutado la evaluación completa ni probado rentabilidad. El motor BTC no se considera adaptado automáticamente a oro o índices. Pendientes D, V y P.

## 8. Alcance de la incubadora

Tres familias: BTC, oro e índices; estos últimos se estudian por separado como Nasdaq/US100 y S&P/US500. Las muestras Dukascopy son cotizaciones CFD de investigación: no se presentan como futuros ni como elección de plataforma. Cada instrumento necesita calendario histórico, unidades, costes, reglas y modelo propios.

Conservar métricas anuales y por escenarios definidos antes de evaluar; separar los años usados para desarrollo de los resultados fuera de muestra. Cinco años favorables durante optimización no son cinco años de evidencia independiente. El circuito será registro → calidad/modelo → desarrollo causal → validación → final independiente único → revisión → PAPER actual → expediente real. Cada transición deja hash, versión y motivo; nunca aprobar por falta de datos.

Binance y/o FinZon quedan como preferencias del usuario pendientes de verificar producto, servicio, cuenta y condiciones. Esta decisión no acredita que FinZon permita ejecutar órdenes ni abre una cuenta. Capital 50 EUR, hasta 1% de riesgo por operación y pérdida total 5 EUR; no garantiza poder financiar cuentas de fondeo. No se habilitan depósitos, pagos ni órdenes.

Las campañas diagnósticas heredadas de 48 meses conservan su carácter exploratorio; no califican bajo este protocolo. Los datasets ya inspeccionados conservan su uso anterior, aunque se descarguen de nuevo.
