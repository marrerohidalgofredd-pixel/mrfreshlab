# Estado del proyecto — 29 de septiembre de 2026

## Punto de partida comprobado
La carpeta v0.11 del usuario contiene exactamente los mismos 14 archivos que el ZIP inicial, más una base de memoria de ejecución. v0.11 NO incluía el núcleo completo v0.9. El núcleo se localizó en el ZIP v0.9 de la carpeta vecina mrfreshlab; no era necesario reconstruirlo. Se conservan los originales.

## Visión y decisiones vigentes del usuario
- Construir una oficina viva de agentes que analicen, tomen decisiones y aprendan de resultados; no un dashboard aislado.
- Conservar los diez departamentos: selección, DCF, riesgo, resultados, cartera, técnico, dividendos, competencia, patrones y macro.
- Mantener Council, prioridad de Risk Gate, Trade Intent, memoria individual y compartida, reuniones, quórum y conflictos auditables.
- No inventar datos: registrar lo que falta y resolverlo cuando haya evidencia o sea necesario.
- PAPER_ONLY durante esta etapa. Binance y MT5 son parte de la visión, no conexiones de ejecución ya terminadas.
- Futuro: multi estrategia, evaluaciones de fondeo, tesorería y expansión de bots/carteras según liquidez. No presentar esos planes como implementados.
- Diseño oficial de referencia: las dos imágenes del 28 de septiembre de 2026 incluidas en referencias_visuales. Áreas deseadas: Research, Trading, Risk, Operaciones, Data, Comité y DevOps; además bloques de inteligencia, ejecución, memoria y management.
- La vista SVG v0.12 fue aceptada SOLO como provisional. El usuario dijo que aún no se parece suficientemente al ecosistema imaginado y pidió seguir, dejando mejores animaciones para después.
- 29 septiembre: «las cosas que te falten estan en nuestra conversacion revisa 10 veces si es necesario no puedes perder el progreso asi para las siguientes v quiero que respaldes todo el progreso y lo añadas automaticamente en la carpeta del extraible o algo asi».

## Entrega v0.13
- Oficina v0.12 conservada; nueva vista muestra el análisis local de v0.9 y sus archivos pendientes.
- Reutiliza los cálculos del núcleo recuperado. No crea votos por inferencia ni finge diez opiniones autónomas de IA.
- Eventos de análisis persistentes, deduplicación y contadores. La política de convertir análisis en votos queda como vacío compartido pendiente.
- La memoria original de demo se respalda y se mantiene separada del modo local.
- Core_v09 conserva el simulador, backtests, analítica, informes y fuentes históricas recuperadas. No están conectados automáticamente al Council nuevo.
- Respaldos antes del arranque, exportador completo, manifiestos SHA-256, referencias y conversaciones empaquetadas.
- 69 pruebas pasan. Se corrigió el cierre de conexiones SQLite en core_v09/app.py y live.py, más el cierre de una conexión en test_analytics.py. No cambia la estrategia.

## Pendientes que NO deben perderse
1. Terminar la comparación de diez acciones con estrategias complementarias, solicitada en «Ayuda para hacerlo». No hay selección de las diez más rentables comprobada ni promesa de acierto.
2. Alimentar un caso de análisis real de principio a fin, contrastar datos y calcular técnico/riesgo/patrones. La bandeja recuperada estaba vacía.
3. Definir cómo los informes producen votos: activo, horizonte, condiciones, frescura, confianza y validación fuera de muestra. Una ficha de research no equivale a LONG o SHORT.
4. Conectar la sesión PAPER/analítica anterior con el nuevo ecosistema sin mezclar las sesiones BTC, research de acciones y datos sintéticos.
5. Ampliar memoria de experiencia: decisión → resultado posterior → utilidad de señales. Idea propuesta en conversaciones; no confundir con memoria colectiva de hechos ya construida.
6. Mejorar la fidelidad visual: salas, más detalle, bots caminando y comunicándose, burbujas, estados de memoria sobre agentes y transiciones ligadas a eventos reales.
7. Binance/MT5, simulador de fondeo y tesorería quedan en la hoja de ruta. No habilitar dinero real por interpretar una conversación histórica.

## Lectura y alcance del rescate
Se revisaron «Continuar Mrfresh v011», «Continuar Mrfresh v0.9», «Implementar plataforma de pruebas», «Operar en Binance» y «Ayuda para hacerlo». Esta última se recorrió en cinco páginas hasta hasMore=false; las demás no ofrecían más páginas. También se exportaron los turnos completados disponibles de la conversación Codex actual.

Los JSON son el texto que devolvió la herramienta, no una exportación universal de la cuenta: pueden contener referencias a adjuntos que no son recuperables como archivos. Se copiaron los 11 adjuntos que la herramienta sí proporcionó, además de las dos imágenes del Escritorio. La instrucción actual del usuario queda transcrita arriba porque el turno en curso no entra necesariamente en la lectura de tareas completadas.

Las cifras de rentabilidad de conversaciones son resultados históricos reportados, no saldos actuales verificados. v0.9 incluye los informes de v0.5/v0.6/v0.7. No se repitieron esas pruebas con datos de mercado actuales en esta entrega.

## Regla para cada próxima entrega
Leer primero este documento y PROGRESO_ACTUAL.json. Contrastar la conversación y el código antes de afirmar que algo falta. Actualizar lo entregado, lo comprobado y lo pendiente. Conservar fuentes y versiones anteriores, incorporar los nuevos mensajes relevantes y empaquetar mediante el sistema de respaldo. Nunca sustituir el contexto por una promesa verbal de que está guardado.

Los resultados válidos de cada análisis se conservan por huella en data/research/results. Si después llega un archivo inválido, el resultado anterior sigue archivado pero no se muestra como vigente. Se incluyen en todos los respaldos.


# v0.14 — Laboratorio histórico terminado

29 de septiembre de 2026. Se retoma el research_lab.py interrumpido, sobre copia consistente de la instalación v0.13. Original del borrador conservado en CONTINUIDAD/borrador_v014.

Implementado: 4 estrategias (tendencia, ruptura, reversión, combinación 2/3), desarrollo 70% y evaluación 30% después del calentamiento; costes base/altos; stops, gaps, límite de pérdidas, exposición y duración; riesgo nominal incluye costes. Señal al cierre anterior, ejecución a apertura siguiente. Informe HTML con curvas, JSON y CSV accesibles desde la oficina y el servidor v0.14.

Datos: 8.712 velas BTCUSDT 1h, 363 días completos, 2025-09-01 a 2026-08-30 exclusivo. Fuente declarada Binance del archivo recuperado; no se descargó ni contrastó de nuevo. SHA-256 en informe. Datos reutilizados anteriormente, no evaluación virgen. Solo largos/efectivo. Sin señales enviadas al Council ni ejecución real.

Validación: 49 tests de integración/memoria/laboratorio/servidor (incluye 39 anteriores y 10 nuevos) + 30 tests core_v09 = 79. Navegador Edge: diez agentes, enlace al laboratorio, 16 filas, cuatro curvas, móvil 390px sin desbordamiento ni errores JS. Imagen revisada. ZIP generado por respaldo.py con CRC y SHA-256.

Pendientes conservados: datos actuales, 10 acciones, política research→votos, 500 días para patrones estacionales, cartera real, experiencia y animaciones. La v0.14 queda terminada dentro de su alcance de laboratorio histórico; no resuelve esos pendientes por inferencia. Próxima v0.15: Execution & Accounts y preparación Tradesyncer.


# Entrega v0.15 — Execution & Accounts

29 de septiembre de 2026. Se completó primero v0.14 (79 pruebas y ZIP verificado) conforme a la corrección del usuario: «Termina el v0.14 para que tengamos esa versión terminada, retoma desde el punto que lo dejaste y luego implementa lo nuevo». Después se añadió esta capa sobre esa entrega.

Implementado: cuentas/grupos líder-seguidoras PAPER, ratios y mapeos de contrato, costes, controles por cuenta, aprobación explícita de Riesgo, Council, bloqueo por entorno, idempotencia, reservas de riesgo abierto, operaciones SQLite atómicas, cierres y eventos persistentes, panel integrado, demo aislada y exportación de referencia manual Tradesyncer. Adaptadores Binance/MT5/Futures bloqueados. No hay conexión al servicio externo.

La conversación móvil decía haber creado otra v0.12 Execution & Accounts y 30 tests sin disponer del ZIP original. No se recuperó su código. Esta implementación se hizo desde los requisitos y la documentación oficial sobre la base real del PC; no se atribuyen a ella esas pruebas antiguas.

Validación actual: 76 tests en tests/ (49 heredados de v0.14, 21 de ejecución y 6 de servidor v0.15) + 30 core_v09 = 106. Incluye LONG/SHORT, costes, mapeo NQ/MNQ, límites agregados, fallo de seguidora bloqueando grupo, caducidad y símbolo, veto y aprobación, kill switch persistente, cierre bajo bloqueo, repetición tras reinicio, concurrencia, rollback de cierres incompletos, cambio UTC, configuración inmutable, bloqueo de adaptadores reales y separación local/demo.

Edge headless: diez agentes; demo de tres cuentas; bloqueo/desbloqueo; ciclo con saldos netos 50185/50036/50018 USD virtuales; persistencia al recargar; repetición rechazada; laboratorio v0.14 con 16 filas; móvil 390px sin desbordamiento; sin errores JavaScript. Imagen inspeccionada. Sintaxis JS comprobada. No se probó instalación en otra máquina; pasos del lanzador comprobados por separado.

Los 111 archivos copiados de v0.13 coinciden en SHA-256 con la instantánea inicial salvo VERSION.json y los dos documentos de continuidad actualizados. Los motores, vistas originales y bases copiadas no se cambiaron. Las pruebas usaron bases temporales; no se empaquetan saldos de demo ejecutada. El ZIP v0.14 queda preservado dentro de continuidad.

Pendientes: política validada research→votos; datos actuales; diez acciones; experiencia y animaciones; conectores reales y conciliación; reglas completas/vigentes de firmas; valoración flotante; stops automáticos; gestión/migración de perfiles existentes. Mantener PAPER_ONLY. El siguiente trabajo acordado es revisar los vídeos del usuario, aún no recibidos.

Empaquetado: respaldo.py verifica CRC y hashes SHA-256 de cada entrada; restauración y lectura de manifiesto comprobadas. Memoria/datos originales del Escritorio intactos. Todas las nuevas funciones están en archivos adicionales.


# v0.16 — verificación y continuidad

Nueva oficina 3D estilizada basada en las referencias originales. Diez puestos existentes y diez salas, incluidas las funciones pendientes como espacios reservados. Ocupación de puestos vinculada a informes locales válidos; laboratorios/memoria/cuentas/quórum usan señales explícitas del backend. Las funciones no implementadas permanecen reservadas. Vista de diseño completa exclusivamente visual.

113 pruebas: 83 en tests/ (76 heredadas + 7 nuevas) y 30 core_v09. Comprueban estados pendientes, activación/retracción, exclusión de demos, requisitos de módulos futuros, conservación del estado, quórum y rutas/recursos locales.

Navegador Edge: sin errores JS; diez salas y diez puestos; preview sin cambios en Council/memoria/cuentas; archivo macro válido en carpeta temporal crea personaje, archivo inválido lo retira; cámara/selección/pausa; preferencia de movimiento reducido; 390px sin desbordamiento; panel anterior disponible; desconexión retira ocupación activa. Escena y captura móvil revisadas. Se probó la exportación/servidor existentes mediante sus pruebas heredadas. No se ha probado en otro PC ni en todos los modelos de GPU.

Render con Three.js r180 descargado del repositorio oficial y empaquetado offline. No hay Blender instalado ni assets externos comerciales. Modelos y texturas creados en código; animaciones ilustrativas. Las pantallas no representan cotizaciones de mercado. La vista es isométrica estilizada, no fotorealista.

Petición nueva conservada: diseñar espacios faltantes como oficinas vacías que reciban personajes o equipamiento cuando estén disponibles los datos/capacidades. Recordatorio condicionado «ya estoy en casa»: pasar vídeos al PC y dar ruta. Ver RECORDATORIO_VIDEOS.md.

Motor v0.15 y entregas anteriores conservados. PAPER_ONLY y separación de demo vigentes. Paquete con respaldo.py, CRC y SHA-256; restauración y SQLite verificados. Los perfiles/cuentas originales no se modificaron. Las pruebas de datos usaron carpetas temporales.


# v0.17 — Ciclo histórico PAPER

Nueva sesión persistente e independiente: histórico BTC → cinco reglas técnicas fijas → Council → Riesgo → compras/cierres simulados → memoria de resultados por operación. No son cinco agentes independientes ni una estrategia validada. Decisiones con la vela anterior cerrada, fills de la siguiente, costes, stop ATR, límite temporal, bloqueo de entradas y cierre en siguiente vela. Los gaps pueden superar el riesgo previsto. Exposición máxima 25%; presupuesto 0,5%, pérdida diaria 200 USDT y suelo 9000 sobre saldo inicial virtual 10000; no reglas de una firma.

Panel /ciclo accesible desde la oficina: avanzar 1/24/168 horas, resultados, posición, reglas y eventos. La animación 3D sigue siendo ilustrativa y las salas locales conservan su activación por informes locales; el replay no rellena departamentos sin datos. No se integró todavía una animación de cada evento ni aprendizaje automático. Experiencias en data/paper_cycle.db, separadas de la memoria colectiva y cuentas v0.15. No envía órdenes reales ni conecta Tradesyncer.

n8n: configuración Docker, lanzador y flujo manual de consulta preparados. NO instalado, NO probado dentro de n8n: red de descarga bloqueada y Docker ausente. Conectividad Docker→servidor loopback pendiente de comprobar. No se habilitó acceso público ni publicación de mensajes. Ver n8n/README.md.

Pruebas: 94 integración/laboratorio/ejecución/oficina/ciclo + 30 core (Python UTF-8). Once nuevas comprueban ausencia de datos futuros, reinicio/idempotencia, concurrencia, conciliación y costes, finalización, kill persistente y cierre, gap de stop, cambio de dataset, límites, rollback y API protegida. Navegador: avance, recarga, bloqueo, móvil y errores JS. No instalación en otro PC ni n8n probado.

Pendientes conservados: datos actuales, política validada research→votos, 10 acciones, aprendizaje/experiencia general, animación del ciclo en salas, conectores reales, reglas de firmas y vídeos del usuario. Cuando diga «ya estoy en casa», recordarle pasar los vídeos originales al PC y dar la ruta.

Actualizacion posterior a entrega: n8n 2.41.3 instalado en la carpeta hermana n8n-local, sin Docker. Flujo de consulta probado con exito contra puerto 8780. Panel localhost:5678 operativo; cuenta de propietario pendiente del usuario. ZIP v0.17 original conservado. Ver n8n-local/LEEME.md. Revision del material del Escritorio iniciada en video-review.


# v0.18 — Catálogo y oficina histórica

30 de septiembre de 2026. Continuación basada en la revisión del vídeo disponible. Los otros dos archivos son miniaturas JPEG; sus vídeos originales siguen pendientes y no bloquean el trabajo.

Implementado: catálogo persistente de cuatro estrategias del laboratorio. Cada versión queda identificada por reglas, parámetros, métricas, dataset y huella del motor. La importación repetida no duplica fichas; evidencia nueva crea una versión nueva. Evaluación de evidencia existente, historial de motivos, revisión manual, pausa, reanudación y retirada. Concurrencia mediante revisión esperada y peticiones idempotentes. No genera nuevas estrategias ni recalcula experimentos.

Filtro exploratorio v1: en las dos evaluaciones (costes base y altos), al menos 20 cierres, retorno positivo, drawdown al cierre máximo 10% y ausencia de bloqueo de riesgo. No constituye validación de rentabilidad. Aprobación manual solo para seguimiento PAPER; no conecta estas cuatro reglas con el ejecutor del replay, que conserva su política independiente. La evidencia no es un holdout virgen: el histórico ya se usó antes.

Oficina: tres vistas diferenciadas (local, histórico PAPER, diseño). El histórico equipa salas según evidencia del catálogo/ciclo y presenta eventos guardados con selección de sala. No genera informes ficticios para ocupar los diez puestos; no cambia el estado local al seleccionar un evento. Los movimientos siguen siendo ilustrativos; no hay nueva animación coreografiada por operación. Un evento histórico no se presenta como ejecución actual. Experiencia muestra resultados, sin aprendizaje automático.

Validación: 106 tests en tests/ (94 heredados, 12 nuevos) y 30 core_v09, total 136. Nuevos: importación/reinicio, versiones, aprobación condicionada, retirada, idempotencia, conflicto de revisión/petición, concurrencia, rechazo atómico de datos inválidos, aprobación/pausa/reanudación, aislamiento visual y rutas protegidas sin alterar ciclo. Navegador Edge: cuatro fichas, evaluación, persistencia al recargar, eventos, cambio de contexto, móvil sin desbordamiento y sin errores JS. Capturas revisadas. Pruebas en bases temporales.

n8n 2.41.3 sigue en la carpeta hermana n8n-local, con cuenta configurada y flujo probado para v0.17:8780. No se instala de nuevo ni se incluyen claves/base privada en este ZIP. v0.18 usa 8781. Lanzador ABRIR_MRFRESH_V018.bat. Entregas anteriores conservadas y SQLite copiado mediante respaldo consistente.

Pendientes: cola de experimentos, generador acotado, robustez ampliada/Monte Carlo, conectar estrategia aprobada con ejecución bajo política explícita, animación de transiciones, datos actuales/multiactivo y conectores. No operaciones reales. El ZIP se verifica por CRC, SHA256 y restauración de bases.


# v0.19 — Cola y variantes acotadas

30 septiembre 2026. Cola SQLite de experimentos históricos y panel /experimentos. Lote determinista de 12 variantes: cuatro reglas heredadas × stop ATR 1.5/2/2.5. Cada variante produce cuatro simulaciones nuevas: desarrollo/evaluación y costes base/altos. Total 48 comparaciones por lote. No crea nuevas reglas de entrada ni usa IA generativa.

Crear lote no lo ejecuta; iniciar/reanudar activa un trabajador del servidor. Pausar detiene entre variantes. Cancelar deja terminales los pendientes y conserva calculados. Repetir Crear no recupera cancelados ni duplica variantes. Los errores se conservan como FAILED; no hay reintentos automáticos. Para otra configuración se requiere una versión explícita del generador.

Cada variante se calcula y guarda atómicamente. Un corte revierte esa variante, que queda pendiente para recalcular al reanudar; no se presenta como completada ni se contabiliza un intento no confirmado. Las peticiones concurrentes se serializan. El arranque pausa la cola. Mientras una variante se calcula, su fila conserva Pendiente hasta confirmar el resultado; la cabecera indica Cola en marcha. El control puede esperar a que termine la variante actual. Worker daemon unido al cierre del servidor; no servicio de Windows, ni actividad al cerrar la aplicación.

Se guardan configuración, hashes de datos y motor, estado, intentos confirmados, error y métricas de las cuatro ventanas/escenarios. No se exporta en esta versión el detalle operación a operación de los nuevos experimentos; sí se conserva la configuración necesaria para reproducirlo. Los resultados no se incorporan automáticamente al catálogo ni al ejecutor. Todas las variantes se muestran, incluidos resultados negativos. Histórico usado antes: no holdout virgen, sin garantía de rentabilidad.

147 pruebas: 117 tests/ y 30 core_v09. Once nuevas cubren deduplicación/límite, pausa/reinicio, cancelación, reproducibilidad, error conservado, concurrencia, pausa de arranque, fin de lote, cambio de fuente, rollback de interrupción y API protegida sin avanzar el replay. Navegador Edge: lote completo de 12/48, cuatro resultados por ficha, recarga persistente, deduplicación, móvil sin desbordamiento y sin errores JS. Capturas revisadas. Datos de pruebas temporales; las entregas anteriores se conservan.

Abrir ABRIR_MRFRESH_V019.bat; puerto 8783. La cola nueva se entrega vacía. n8n permanece fuera del paquete y su flujo original continúa apuntando a v0.17:8780. No se cambió la cuenta ni las credenciales de n8n.

Pendiente: robustez ampliada/Monte Carlo, promoción explícita de resultados al catálogo con evidencias completas, conexión controlada a ejecución, más datos y reglas generadoras, visualización del trabajador en la oficina. La oficina conserva los contextos de v0.18; la actividad de la cola se ve en el panel Experimentos. Vídeos originales de las dos miniaturas pendientes sin bloquear trabajo. PAPER_ONLY.


# v0.20 — Robustez y candidatos revisados

30 septiembre 2026. Informe persistente por variante completada: tres subventanas contiguas del tramo de evaluación, escenario adverso con comisión 0,20% y deslizamiento 0,25% por lado y 200 remuestreos Monte Carlo con semilla derivada del ID del experimento. Se conservan hashes de datos, motor y protocolo, configuración, métricas y limitaciones.

Las tres ventanas reinician saldo y posición y liquidan al final: son sensibilidad temporal, no walk-forward con optimización. El histórico ya se utilizó anteriormente; no holdout virgen. Monte Carlo remuestrea con reemplazo PnL netos fijos sobre 10000 USDT, sin recomponer precios/fills/capitalización ni preservar dependencia temporal. Se muestran percentiles diagnósticos, no probabilidades de éxito. Sin operaciones, Monte Carlo queda insuficiente. No participa en aprobación automática.

Controles exploratorios adicionales: 2/3 ventanas con retorno positivo, al menos 5 cierres por ventana, caída máxima ≤10% y sin bloqueo en todas, retorno positivo bajo costes adversos sin bloqueo. Estos umbrales no están validados como selección rentable. Se suman a los 8 controles anteriores cuando una ficha proviene de estos experimentos. Las cuatro fichas históricas originales mantienen su política previa.

Flujo explícito: completar variante → calcular robustez → revisar informe → escribir motivo → incorporar CANDIDATA al catálogo → evaluar. Puede incorporarse una variante con controles fallidos para conservar/revisar evidencia; esa incorporación no equivale a aprobación. La evaluación muestra todos los fallos y bloquea aprobación si alguno falla. Duplicados conservan la ficha y su estado actual. No se cambian órdenes, política del replay ni cuentas. Fuente/motor cambiados bloquean la incorporación. Informes de protocolos previos se conservan en la base, pero solo el protocolo actual se usa para nuevas incorporaciones.

156 pruebas: 126 tests/ y 30 core. Nueve nuevas: bloqueo de variante pendiente, informe determinista/cache, ventanas contiguas, informe y motivo obligatorios, procedencia/deduplicación, evaluación sin saltar robustez, cambio de fuente, semilla/ausencia de operaciones y caso Monte Carlo constante conocido. Edge: lote, informe, incorporación, repetición sin duplicados, 12 controles en catálogo, móvil sin desbordamiento y sin errores JS. Capturas revisadas. Bases temporales para pruebas.

Puerto 8785, lanzador ABRIR_MRFRESH_V020.bat. Versiones anteriores conservadas. n8n continúa como instalación separada con flujo original a v0.17:8780; esta entrega no cambia sus credenciales ni ese flujo. Copia ZIP verificada con CRC/SHA256 y restauración SQLite.

Pendientes: más datos independientes; Monte Carlo por bloques u otros modelos de estrés; detalle de operaciones exportable por experimento; promoción controlada de una estrategia al ejecutor PAPER; visualización de la cola en la oficina. No trading real. Los dos vídeos originales que ahora solo son miniaturas siguen pendientes sin bloquear trabajo.


# v0.21 — Investigación y Estudio

30 septiembre 2026. Nueva sala 3D con dos puestos ilustrativos: investigación/noticias y revisión social. Once salas en total. Tres líneas de investigación elegidas por el usuario: criptomonedas, índices/futuros y acciones. Panel /investigacion, puerto 8787, ABRIR_MRFRESH_V021.bat. Versiones previas conservadas.

Noticias RSS públicas: CoinDesk, CNBC y Federal Reserve. Consulta inmediata y cada cinco minutos mientras el servidor esté funcionando. Estado, fecha de consulta y publicación visibles; fechas ausentes, futuras o mayores de 72 horas no son recientes. Clasificación léxica inglesa del titular, no medición de sentimiento de mercado, análisis del artículo ni señal de trading. Verificación externa: 75 titulares, tres fuentes correctas. Si falla la red se conserva el contexto y se muestra el fallo. No streaming garantizado.

Exploración social: automatización heartbeat de Codex activa cada seis horas, ID investigaci-n-social-mrfreshlab, asociada a esta tarea. Hasta cinco fuentes nuevas por recorrido en los tres mercados, sin duplicar URLs ni confundir snippets con vídeos examinados. No APIs sociales conectadas; la búsqueda pública inicial no produjo reels verificados y TikTok bloqueó acceso automatizado. No se sortea ese bloqueo. Los enlaces nuevos entran sin revisión. Si el servidor está apagado se guardan en research-inbox del espacio de trabajo. La automatización vive en Codex, no dentro del ZIP; requiere disponibilidad de la aplicación/equipo. No publica mensajes ni opera cuentas.

Flujo persistente: bandeja → fuente revisada + reglas implementadas + histórico del símbolo → una variante histórica PAPER → robustez v0.20 → incorporación al catálogo y evaluación → tres controles programados (datos/método, riesgo, evidencia) → revisión humana. No son tres agentes IA independientes. Propuestas sin revisar, reglas nuevas y mercados sin datos quedan separados y no se simulan con datos de otro símbolo. Las plantillas de prueba disponibles son tendencia, ruptura, reversión y combinación 2/3; BTCUSDT es el único histórico conectado. Las ideas de código requieren desarrollo posterior. El formulario de versión revisada conserva la propuesta anterior.

Pruebas PAPER significa backtest histórico de una plantilla y configuración; no ejecución con cotizaciones actuales ni despliegue de código procedente de reels. Conserva las limitaciones de v0.20: histórico reutilizado, controles exploratorios no validados como selección rentable, Monte Carlo diagnóstico. Pausa compartida con cola de experimentos; al reiniciar la cola queda pausada según diseño previo, pudiendo reactivarse con Activar flujo PAPER. La configuración automática permite arrancar al aceptar una nueva propuesta compatible. Trabajos cancelados no se reintentan automáticamente.

Si todos los controles pasan, se requiere decisión humana con motivo. Preparar expediente lo coloca en REAL_AREA_BLOCKED; no activa dinero real, no enlaza el ejecutor ni transfiere capital. Requisitos pendientes visibles: bróker/conciliación, capital e instrumentos/límites, validación independiente y PAPER con datos actuales, autorización concreta de activación. Un expediente no demuestra fiabilidad futura.

Validación: 137 pruebas de integración/unidad + 30 del core (167). Once nuevas cubren recorrido real, deduplicación, revisión obligatoria, datos de otros mercados, desarrollo pendiente, pausa, no saltar revisión, expediente real bloqueado, URLs, cancelación y fallos/fechas RSS. Edge: once salas, formulario, prueba automática de tendencia rechazada por evidencia, acción sin datos bloqueada, guardia de token, móvil sin desbordamiento y sin errores JavaScript. Capturas revisadas. Pruebas con bases temporales, sin sembrar propuestas ficticias en la oficina real. Tres fuentes RSS verificadas por red. Respaldo CRC/SHA256 y restauración SQLite verificados.

Pendiente: datos independientes para índices/futuros y acciones, conectores autorizados de vídeo/transcripción, desarrollo de estrategias nuevas que lleguen a la bandeja, análisis de contexto más profundo, PAPER con datos actuales y validación de activación real. El flujo n8n existente permanece separado y lee v0.17:8780; esta versión no ha cambiado sus credenciales ni su flujo. Los dos vídeos que eran miniaturas siguen pendientes sin bloquear trabajo.


# v0.22 — Evidencia reproducible por experimento

2026-09-30. V-01 terminado para las cuatro plantillas y variantes de la cola actual. Desde Experimentos, seleccionar una variante calculada y pulsar Descargar evidencia completa. El servidor recalcula sus cuatro escenarios con el código/datos correspondientes y exige igualdad de métricas guardadas. Motor, fuente, identidad o resultados incompatibles bloquean la exportación. No modifica resultados ni estados del catálogo.

ZIP autónomo: datos originales, código de simulación y cola, configuración, resultados completos, CSV de operaciones/curvas/señales, informe HTML, revisiones relacionadas y manifiesto SHA256. Ejecutar evidence_replay.py con Python 3.10+ después de extraer un paquete de confianza: comprueba integridad y reproduce operaciones, curvas y señales. No requiere la instalación, red, bróker o claves. Versiones de Python distintas pueden causar una diferencia: se informa como fallo. SHA256 respecto al manifiesto no acredita autenticidad ante un atacante que reescriba el paquete entero.

Señales por barra son entradas al simulador, no órdenes; las operaciones incluyen motivos de salida. Marcas intrabar no determinan el instante dentro de la vela. Las revisiones de catálogo/propuestas y robustez se conservan como instantáneas; la exportación no vuelve a decidir, ni recalcula opiniones humanas. Historial completo por ficha, sin el límite de 100 eventos de la UI. La instantánea de propuestas y la de catálogo se leen por separado y se identifican como tales, no una transacción conjunta entre bases. No incluye claves ni registros de cuentas; sí puede contener notas de revisión del proyecto.

No aplica el nuevo protocolo A-03: el motor histórico anterior permanece idéntico, incluida su identidad/hash. Datos reutilizados; no validación independiente, no PAPER actual ni habilitación real. El bootstrap y las ventanas de robustez no se reejecutan con el comando de reproducción de los cuatro escenarios; su informe se conserva si ya existe en la ficha relacionada. Las ideas nuevas y otros mercados siguen pendientes.

Verificación: 143 tests/ + 30 core = 173 pruebas superadas. Seis nuevas cubren pendientes/IDs inválidos, reproducción independiente e integridad sin mutación, fuente cambiada, métricas alteradas, motor incompatible e historial superior a 100 eventos. Edge: descarga ZIP desde UI, guardia de token, móvil sin desbordamiento y sin errores JS. ZIP descargado extraído a carpeta temporal: cuatro escenarios y 300 cierres reproducidos exactamente sobre el histórico completo (son operaciones sumadas entre escenarios, no 300 observaciones independientes). Pruebas sobre bases temporales. Corregida sincronización de botones durante acciones de cola para evitar clics ignorados mientras una pausa terminaba.

Puerto 8789, ABRIR_MRFRESH_V022.bat. Versiones anteriores preservadas. El servicio social de Codex sigue apuntando a v0.21:8787; n8n a v0.17:8780. Las bases de v0.22 son copia consistente del estado al crear la entrega; cambios posteriores en servidores anteriores no se sincronizan. Unificar servicios/automatizaciones es pendiente operativo, no se afirma migración continua. Copia de la lista maestra y estudios incluida en continuidad; fuente principal en la raíz del espacio de trabajo.

Siguiente: elección de instrumento/proveedor (A-01/A-04) y datos independientes (D-02/D-03), o implementación del protocolo de validación V-02. No reabrir A-03 ni V-01 por notas históricas anteriores.

# v0.23 — Simulador del presupuesto inicial

2026-09-30. Nueva pantalla /presupuesto, puerto 8791, ABRIR_MRFRESH_V023.bat. Componente aislado budget_preview.py: 50 EUR iniciales, pérdida total 5 EUR (10%), piso 45 EUR. Compra spot sin deuda con precios/costes expresados en EUR. No conectado a cuentas, cotizaciones, ledger ni ejecutor.

Recibe historial hipotético completo empezando en 50, equity neta de liquidación, efectivo, reserva de pérdida adicional de posiciones existentes, riesgo solicitado, entrada/stop, comisiones/deslizamiento por lado, mínimos, paso y límite de exposición. Campos obligatorios; no presupone costes ausentes iguales a cero. Usa Decimal y redondea cantidad hacia abajo. Dimensiona por el menor entre riesgo disponible y capital permitido, incluye comisiones de entrada/salida y deslizamiento. Rechaza cantidades que no alcanzan mínimos. Los beneficios no amplían el presupuesto de riesgo sobre 5 EUR. Pérdida neta respecto al capital inicial y reserva consumen ese presupuesto; no es suma bruta de todas las operaciones perdedoras.

Si cualquier punto de equity llega a 45 o menos, el escenario queda bloqueado aunque se recupere después. Esta memoria solo existe en el historial suministrado: no persiste entre escenarios independientes ni protege una cuenta real. Falta acordar con el usuario la contabilidad definitiva de pérdidas, límites diarios/por operación, exposición y tratamiento de posiciones abiertas. Stops y modelo no garantizan pérdida máxima por gaps, deslizamiento extraordinario o fallos.

Interfaz: valores de ejemplo identificados como ficticios (precio 100, stop 98, coste .001 por lado, riesgo .25 EUR). No son precios BTC actuales, tarifas de un proveedor ni límites de riesgo aprobados. El resultado CABE EN LA HIPÓTESIS solo comprueba aritmética y restricciones introducidas; no rentabilidad ni viabilidad real del capital. Nuevos escenarios no simulan una estrategia ni una cuenta de fondeo.

185 pruebas superadas: 155 tests/ y 30 core. Doce nuevas: costes/riesgo, umbral de pérdidas, bloqueo tras recuperación, ganancias sin ampliar presupuesto, reservas, saldo restante, mínimos de cantidad/notional, efectivo con comisión, números inválidos, coste ausente y rechazo de deuda/reinicio incompatible. Navegador Edge: cálculo, bloqueo por historial, mínimos, móvil sin desbordamiento, guardia de token y ausencia de errores JS. Capturas revisadas. Datos de usuario/estrategias existentes preservados; tests con bases temporales.

A-02 y F-02 avanzan pero siguen abiertos: falta proveedor y condiciones verificadas, límites completos, firma de fondeo y validación integrada. No nuevas casillas completas sin esos requisitos. PAPER_ONLY. La versión anterior permanece intacta; bases copiadas al crear entrega, sin sincronizar servidores viejos. Social sigue v0.21:8787 y n8n v0.17:8780. Consolidación de servicios pendiente.

# v0.24 — Límite individual del 1 %

2026-09-30. El simulador de presupuesto aplica en servidor min(riesgo solicitado, 1% de min(50 EUR, equity actual), presupuesto total restante después de pérdidas/reservas). El coste y deslizamiento modelados de ambos lados están incluidos en el riesgo. Nunca redondea hacia arriba para mínimos. Ganancias no elevan el techo de 0,50 EUR; pérdidas lo reducen (47 EUR → 0,47 EUR). Esta elección conservadora para la base del porcentaje se comunica explícitamente y no autoriza aumentar riesgo en el futuro. El tope agregado permanece 5 EUR y se conserva bloqueo al tocar 45 en el historial.

La UI muestra el límite individual y si recortó la solicitud. Ejemplos de precios/costes siguen siendo ficticios. Solo compra spot simulada en EUR, sin deuda ni cuenta conectada. No se ha instalado un control real persistente: cada escenario usa el historial proporcionado. Stops/modelo no garantizan una pérdida máxima real. No implementa límites diarios/semanales ni prueba rentabilidad.

190 pruebas: 160 tests/ + 30 core. Cinco nuevas prueban solicitud excesiva, capital reducido, ganancias sin ampliación, presupuesto agregado prioritario y solicitud menor respetada. Edge comprueba solicitud de 5 EUR reducida al límite 0,50, bloqueo por pérdidas, mínimos, token, móvil y ausencia de errores JS. Versiones anteriores preservadas. ZIP verificado con CRC/SHA256 y restauración SQLite.

Puerto8793, ABRIR_MRFRESH_V024.bat. Social permanece v21:8787 y n8n v17:8780; bases de nuevas versiones se copian al crear entrega y no sincronizan cambios posteriores de otros servidores. A-02/F-02 siguen parciales: faltan condiciones reales del proveedor, límites restantes, integración y firma de fondeo. Solo se completa la subtarea de imponer el 1% en el simulador.

# v0.25 — Separación temporal de pruebas

2026-09-30. Nueva pantalla /validacion y endpoint de solo lectura /api/temporal-validation, puerto 8795. Módulo temporal_validation.py, aislado del catálogo y del ejecutor. Motor research_lab.py preservado byte a byte.

Plan de calendario conforme al apartado temporal A-03: mínimo 48 meses consecutivos, desarrollo de al menos 24 meses, validación reservada 12 y final reservado 12. El histórico actual tiene 363 días (2025-09-01 a 2026-08-30) y ya se utilizó: informe EVIDENCIA_INSUFICIENTE, cero etapas ejecutadas, sin evaluación final ni estrategia aprobada. No se acorta el protocolo.

Implementada comprobación expansiva de desarrollo: cuatro bloques trimestrales; selección con prefijo pasado, calentamiento causal, ejecución de señal en barra siguiente, reinicio sin posición y liquidación con costes al cierre de cada ventana. Doce candidatas predefinidas (cuatro plantillas por tres stops); registro de todos los resultados y huella de decisión anterior a evaluar. Selección diagnóstica: beneficio neto positivo, algún cierre, sin bloqueo y caída de cierre <=10%; máximo retorno y desempate lexical estable. Si ninguna cumple, NO_OPERAR. No implica selección estadísticamente fiable. Cada bloque usa saldo virtual independiente; no presentar sus rendimientos como una cartera continua.

El comando temporal_validation.py --output NUEVA_CARPETA genera JSON/HTML sin sobrescribir informes previos. --run-development calcula solo desarrollo si hay suficiente calendario; no calcula validación ni final. El informe producido sobre datos actuales está en data/validacion_temporal/2026-09-30_v025/. La página consulta el estado actual de la fuente, no el archivo exportado. La lectura de integridad abarca el archivo completo: aún no hay almacén sellado de muestra final ni registro de accesos. Presupuesto máximo 12 por ejecución, todavía no por campaña persistente. No hay purga de etiquetas ML ni embargo estadístico: las reglas actuales no entrenan etiquetas y las operaciones se liquidan en límites. No confundir reiniciar posiciones con purgar cualquier modelo futuro.

Validación: 172 tests/ y 30 core = 202 pruebas superadas. Doce nuevas cubren calendario/bisiesto, insuficiencia, no solapamiento, cambios futuros sin alterar selección, precios posteriores sin efecto, cierre/reinicio y reconciliación de costes, abstención, candidatos inválidos/límite/duplicados, HTML seguro, reserva de validación/final y rutas/host. Pruebas de causalidad ejecutan el simulador con datos sintéticos; la prueba de orquestación sustituye el ejecutor para comprobar los límites de cuatro ventanas. No se afirma haber ejecutado 48 meses de backtest real. Navegador Edge: navegación desde oficina, contenido correcto, móvil sin desbordamiento y sin errores JS; capturas revisadas.

V-02, V-03 y VID-VAL-01 permanecen parciales. Subtarea V-02A completada: infraestructura causal de desarrollo y diagnóstico de insuficiencia. Pendiente: datos independientes documentados, campañas persistentes con todos los intentos/fallos, registro previo y control de accesos, validación/final y resto de criterios A-03, aplicación al comité y PAPER actual.

PAPER_ONLY. Límite simulado 1% individual y 5 EUR total preservado, sin cuenta real. Versiones publicadas intactas. Bases copiadas con SQLite backup; no sincronización posterior entre servidores. Social conserva v0.21:8787 y n8n v0.17:8780. No se modificaron sus automatizaciones. Lanzador ABRIR_MRFRESH_V025.bat. Respaldo por respaldo.py con manifiesto y verificación de ZIP/hashes/restauración SQLite.

# v0.26 — Registro persistente de campañas y acceso final

2026-09-30. PAPER_ONLY. Pantalla /campanas, puerto8797; enlace desde oficina y validación. campaigns.py y data/campaigns.db añaden campañas con manifiesto, instantánea de datos, código, calendario y hasta12 configuraciones únicas fijadas antes de ensayos. No existe modificación de candidatas dentro de una campaña. Las bases anteriores, el motor research_lab.py y cuentas se conservan.

Ensayos registrados: desarrollo ejecuta las etapas causales de v0.25 por candidata; validación ejecuta su ventana reservada después de desarrollo. Estados RUNNING/COMPLETED/FAILED con fechas, resultado o error y eventos. El intento se confirma en SQLite antes del cálculo. No se repite un ensayo con otra solicitud; reusar el mismo identificador y contenido consulta el intento existente. Una solicitud con contenido distinto se rechaza. Una interrupción abrupta deja RUNNING visible, sin reejecución automática ni borrado. El máximo12 es de configuraciones, no de llamadas; cada una tiene sus fases registradas.

Finalista: se fija con motivo después de documentar validación de todas las candidatas (completada o fallida); la elegida debe estar completada. Fijarla no significa que cumpla A-03. Se bloquean ensayos nuevos y cambios posteriores de finalista. El acceso final requiere muestra declarada no utilizada, calendario suficiente y candidata fijada. Una transacción BEGIN IMMEDIATE consume el permiso antes del cálculo, registra el periodo y evita accesos simultáneos. El acceso permanece consumido ante errores o interrupciones. Otra campaña de la misma base e identificador de instrumento no puede abrir un periodo final solapado, aunque cambie el nombre o la copia del archivo. Se pueden releer los resultados existentes sin recalcular. Estados finales siguen sin aprobar una estrategia.

Límites del alcance: control de la aplicación, no cifrado/aislamiento de archivos ni protección contra edición directa de SQLite. La declaración de uso previo no certifica independencia; D-02/D-03 siguen pendientes. Los identificadores de instrumentos se normalizan a mayúsculas, pero no se resuelven aliases/proveedores equivalentes. Bases/copias históricas distintas no comparten el registro. Métodos antiguos del laboratorio y CLI temporal aislado siguen siendo exploratorios y no se importan automáticamente: solo campañas.py aplica este registro. La lectura de datos originales durante importación verifica integridad; no equivale a un almacén final secreto. Registrar otra campaña no demuestra independencia ni corrige selección múltiple. Falta auditar campañas relacionadas y sensibilidad vecina; no se afirma protección estadística completa.

No se implementan aún todos los escenarios adversos, muestra mínima, estabilidad, referencias ni comité A-03. run(final) es un cálculo histórico diagnóstico de una finalista, no una aprobación ni conexión al ejecutor. La interfaz actual solo crea campañas del histórico disponible y consulta sus reglas/historial; no ofrece botones de ejecución final. La API HTTP de creación acepta exclusivamente fuente local y requiere token/origen/host. Los ensayos y fijación se operan por módulo/CLI; la incorporación de nuevos proveedores necesita desarrollo posterior.

Comandos disponibles: campaigns.py list; campaigns.py show ID; campaigns.py create-current NOMBRE; campaigns.py run ID CANDIDATA development|validation|final SOLICITUD; campaigns.py freeze ID CANDIDATA MOTIVO. Usar --db para una base explícita. Nunca introducir credenciales en nombres/motivos.

Campaña real del proyecto registrada: BTC, 363 días ya utilizados,12 configuraciones,0 ensayos,INSUFFICIENT. No se simularon resultados nuevos sobre esos datos ni se abrió final. La instantánea original se conserva en la base. El bloqueo por historial insuficiente y por uso previo impide aprovecharla como confirmación nueva.

Validación:186 pruebas tests/ +30 core =216 superadas. Catorce nuevas: insuficiencia y evento de rechazo; persistencia; presupuesto/candidata desconocida; prerequisitos; final único y consulta idempotente; fallo; interrupción; solapamiento entre campañas; muestra reutilizada/desconocida; concurrencia; alteración de datos; cambio de código/manifiesto/solicitud; ocultación de velas en consulta; servidor local/token/demo. Para ejercitar las transiciones se usa calendario corto sustituido exclusivamente en pruebas y precios sintéticos, con simulador real. No es validación de48 meses de mercado. Navegador Edge: crear campaña en base temporal, recargar y conservarla, navegar desde oficina, móvil sin desbordamiento y sin errores JS; capturas revisadas. Respaldo por respaldo.py, ZIP/SHA256 y restauración SQLite verificados.

V-03A completado para el nuevo flujo. V-02/V-03/VID-VAL-01 siguen parciales por datos independientes y criterios restantes. Siguiente: manifiestos de datos/procedencia y uso previo verificables, costes e instrumento, completar A-03 y conectar el comité. Servicios sociales v21:8787 y n8n v17:8780 siguen sin sincronizar bases; no se cambian. v0.25 intacta. Límites del simulador de presupuesto intactos:1% individual y5EUR total, sin cuenta real.

# v0.27 — Histórico BTC ampliado y auditado

2026-09-30. PAPER_ONLY. Adquisición de 48 meses oficiales BTCUSDT spot/1h/UTC, septiembre2022 a agosto2026 inclusive.35.063 velas,48 ZIP originales y48 CHECKSUM SHA256 verificados, normalización ms/us según formato oficial. Archivo original de363 días preservado sin sustituirlo. Nuevo conjunto separado en data/history/BTCUSDT_1h_2022-09_2026-08/, con manifest.json, candles.json, originales y evidencia API. Informe detallado INFORME.md en esa carpeta.

Cero duplicados y cero OHLCV inválidos. Una hora ausente:2023-03-24 13:00–14:00 UTC; vela previa con cierre anticipado. REST oficial y mensual coinciden. No se rellenó ni se infirió precio/volumen. Importación terminada con incidencia conservada. El motor estricto rechaza huecos y la política D-05 está pendiente; no se registra campaña nueva ni se activa el conjunto como fuente por defecto de backtests. Las8.712 velas antiguas se solapan y coinciden sin diferencias. Muestra final reutilizada, no independiente. No se ejecutó nueva estrategia ni evaluación final.

history_import.py descarga/cachea archivos públicos y verifica checksum/esquema/fechas/OHLCV/cobertura mensual; rechaza duplicados y datos inválidos, conserva huecos en auditoría sin rellenarlos. Impide sobrescribir una entrega con manifest.json. Las descargas se reanudaron tras un fallo transitorio de conexión. A la auditoría se adjuntó respuesta de contraste REST, su URL/hash y detalle del cierre anticipado. No implica alimentación en directo ni septiembre2026 parcial.

Pantalla /historico puerto8799 con enlace desde oficina; ABRIR_MRFRESH_V027.bat. /campanas y /validacion conservan el conjunto anterior: fuente heredada claramente separada del nuevo archivo auditado. campaign ledger anterior conservado, sin mutar manifiestos ni ampliar finalistas. Datos y versiones anteriores preservados; social v21:8787/n8n v17:8780 sin cambios.

222 pruebas superadas:192 tests/ +30 core. Seis nuevas para normalización de milisegundos/microsegundos, huecos sin relleno, cierre inválido, duplicados/no finitos/OHLCV, checksum alterado y comparación de uso anterior. Auditoría de los48 archivos reales adicional a los fixtures de tests. Navegador Edge: navegación, cifras, móvil sin desbordamiento y sin errores JS; captura revisada. ZIP por respaldo.py con hashes verificados y restauración SQLite.

D-02-BTC-01 completado para adquisición/auditoría del periodo. D-02 general, D-03 y D-05 siguen abiertos: instrumento/proveedor operativo, independencia y política de discontinuidades. Siguiente: resolver D-05 en una versión nueva y después estudio del siguiente mercado, oro, concretando vehículo/fuente; no mezclar XAUUSD, futuros GC/MGC o ETC. Documento ORO_COMPARATIVA_v1.md ya disponible.

# v0.28 — Política conservadora de interrupciones históricas

2026-09-30. Nuevo motor auxiliar research_gap.py y diagnóstico gap_report.py. research_lab.py, datos y campañas anteriores preservados. No se modifica retroactivamente su hash ni resultados. Solo histórico PAPER, sin órdenes reales.

Política: ante separación de horas o vela anterior marcada parcial, una posición abierta detiene el diagnóstico sin inventar fill, cierre ni evolución de PnL. Estado INCOMPLETE_OPEN_POSITION, final_equity/return_pct/max_drawdown_close_pct nulos; conserva último valor observado, operaciones previas y cantidad pendiente sin presentarlos como cierre. Si está plano, suprime señal anterior al hueco y reinicia calentamiento: requiere101 velas completas consecutivas antes de emitir otra señal para ejecución en la barra siguiente. La parcialidad se usa al cerrarse la barra, no para evitar retrospectivamente una entrada en su apertura. No se crean velas ni precios de relleno. No acepta señales precalculadas externas que evadan el control. Duplicados, OHLCV/no finitos/fechas futuras siguen rechazados. La posición no se liquida antes de un hueco por conocer el futuro.

Diagnóstico registrado antes del cálculo en data/gap_diagnostic_v028/registro.json: cuatro plantillas existentes, Config fija y fechas2022-09-01 a2024-09-01 exclusivo (primeros24 meses). Estados PENDING/RUNNING/COMPLETED/FAILED y huellas de fuente/motor; carpeta nueva obligatoria, escritura atómica del registro. Completado no significa aprobado: resultado de tendencia INCOMPLETE_OPEN_POSITION por exposición al hueco, las otras tres DIAGNOSTIC_ONLY. No se examinó rendimiento de validación/final. Informes completos por plantilla y resumen guardados. Este registro separado no sustituye la base de campañas ni su presupuesto de selección; no se optimizaron parámetros ni se eligió ganadora.

La referencia de valores simulados es Config del laboratorio histórico (10000 USDT), no cuenta del usuario de50 EUR. No hay garantías sobre precios durante el tramo ausente ni riesgo de liquidación. Dos eventos corresponden a la misma incidencia: vela parcial y hueco posterior, no dos huecos independientes.

Verificación:200 tests/ +30 core =230 pruebas. Ocho nuevas: igualdad con motor anterior sin interrupciones, posición incierta sin salida inventada, reanudación plana tras101 barras, parcialidad, futuro sin efecto previo, rechazo de inválidos/futuro, bloqueo de señales externas y preservación de datos/sin aprobación. Cuatro diagnósticos adicionales sobre datos reales de desarrollo. Navegador Edge: navegación desde oficina, incompleta visible, móvil sin desbordamiento de página y sin errores JS; tabla desplazable, captura revisada. ZIP/hashes/restauración SQLite verificados con respaldo.py.

Pantalla /interrupciones puerto8801, ABRIR_MRFRESH_V028.bat. Nueva entrada desde oficina y desde /historico. El importador y la campaña heredada siguen con su política estricta: falta integrar este tratamiento en un protocolo explícito de campañas y criterios A-03, sin hacer pasar el hueco por48 meses perfectamente continuos. D-05-BTC-01 terminado para este diagnóstico; D-05 general sigue parcial (datos actuales retrasados, sesiones/correcciones y ejecutor pendientes). Independencia D-03 sigue sin resolver. Social8787/n8n8780 sin cambios.

Siguiente: integrar política en campañas con clasificación explícita de evidencia incompleta y protocolo de datos; después continuar estudio de oro con vehículo/fuente definidos. No activar real ni dar por rentable una plantilla.

# v0.29 — Interrupciones integradas en campañas

2026-09-30. Nueva campaña del BTC ampliado en data/campaigns.db, con política GAP_DIAGNOSTIC_V1 explícita en el manifiesto. Conserva referencia al protocolo base A-03 sin modificarlo ni afirmar que el hueco satisface su continuidad. campaign_gap.py separa desarrollo/validación/final por fechas UTC y busca índices reales; la hora ausente no desplaza los límites por contar filas como horas. Comprueba huella del archivo y registra metadatos de parcialidad y hash del manifiesto de procedencia. Nuevas identidades de código incluyen research_gap.py y campaign_gap.py; campañas anteriores quedan legibles, sin reinterpretarlas con otro código.

campañas.py integra research_gap.py en campañas con esa política. Desarrollo usa el bloque de desarrollo completo y parámetros fijos (diagnóstico, no walk-forward adaptativo); validación diagnóstica requiere desarrollo COMPLETED. Resultado con posición incierta produce intento INCOMPLETE, conserva PnL previo/exposición sin métricas finales y bloquea validación. Consulta idempotente conserva INCOMPLETE tras reabrir la base. Toda campaña GAP_DIAGNOSTIC_V1 bloquea freeze y final, incluso si todas sus pruebas terminan y aunque se declare dato no utilizado. El resto de campañas conserva el protocolo estricto de origen; no se relaja A-03 para obtener aprobación.

Se registra y repite la comprobación de integración de v0.28 sobre los primeros24 meses, cuatro plantillas stop2 fijo (no se prueban12 variantes ni se selecciona ganadora). Procedencia identifica que es repetición, no evidencia independiente. Tendencia INCOMPLETE y otras3 COMPLETED/DIAGNOSTIC_ONLY. Cero validaciones nuevas y cero evaluaciones finales. Campaña original363d preservada. Motor research_lab.py y archivos fuente sin cambios.

Interfaz /campanas puerto8803: formulario registra ampliación con4 configuraciones congeladas mediante /api/campaigns/create-expanded; conservar /api/campaigns/create para el flujo anterior. Ambas rutas usan controles locales/token/origen. Registro muestra resultados de ensayos en español y bloqueo de final para diagnósticos. Ensayos se ejecutan mediante módulo/CLI existente, no automáticamente al guardar campaña. Lanzador ABRIR_MRFRESH_V029.bat.

Validación:206 tests/ +30 core =236 superadas. Seis nuevas cubren INCOMPLETE persistente y sin avance, bloqueo final incluso con declaración no utilizada, diagnóstico completo sin permiso de finalista, índices de calendario correctos con hora faltante, metadatos parciales inválidos y rechazo de huecos por flujo estricto. Comprobación HTTP de creación ampliada sobre base temporal; navegador Edge con campaña guardada, navegación, estados, etiquetas y móvil sin desbordamiento/errores JS. ZIP/hashes y restauración SQLite verificados.

D-05-BTC-02 completado: política conectada al nuevo registro de campañas y bloqueo por evidencia incompleta. D-05 general sigue parcial por datos actuales, retrasos/correcciones y ejecutor. D-03 y resto de A-03 siguen pendientes; no independencia ni estrategias aprobadas. La vista temporal heredada continúa ligada al dataset anterior y las campañas antiguas conservan su historia. Social8787/n8n8780 sin cambios; sin sincronización de otras bases.

Siguiente: avanzar estudio de oro, concretando fuente/vehículo antes de usar datos; y completar independencia, costes y validación A-03. PAPER_ONLY, sin cuenta real ni cambio de límites del presupuesto.


## Primera entrega OCT-01 — v0.30 — 2026-10-01
Base de desarrollo vigente: Mrfresh_Trading_Floor_v0.30. Servicio local http://127.0.0.1:8805/; identidad y rutas en /sistema. Lanzador ABRIR_MRFRESH.bat con bloqueo de instancia, reserva previa de puerto y respaldo verificado. Los alias BAT de esta copia conducen a la misma versión. No repite tests ni recalcula laboratorio en cada apertura. Trabajadores históricos y RSS deshabilitados por defecto.

241 pruebas superadas (211 tests/ +30 core_v09). Cinco nuevas prueban bloqueo/liberación, puerto ocupado sin crear bases, identidad/HTTP/cola, restauración con preservación de filas y rechazo de corrupción/destino existente/rutas inseguras. Logs pruebas_v030.log y pruebas_core_v030.log. Respaldo completo restaurado en ../verificacion_v030_20261001; hashes y SQLite verificados; servidor restaurado inicializado en puerto efímero y cerrado. Instancia final 8805 responde; intento duplicado 8806 rechazado. Oficina y /sistema inspeccionados en navegador.

Inventario: CONTINUIDAD/INVENTARIO_v030.json; 24 snapshots de bases anteriores preservados por SQLite. Orígenes v0.17:8780, v0.21:8787, v0.29:8803 conservados. Copia consistente por base, no instantánea transaccional global; no se mezclan saldos/historiales. n8n y búsqueda social siguen pendientes de reconciliación. OCT-01 EN CURSO; S-01/S-04/P-02 no se dan por completos.

Siguiente acción: comparar registros pendientes/activos entre versiones, definir qué historial se conserva como archivo y qué se importa con procedencia; probar coherencia y cambio de lectores antes de retirar servidores anteriores. Después OCT-02, captura BTC actual. Mantener oro-piloto-5 y final reservado. PAPER_ONLY; sin bróker ni órdenes reales. Tokens exactos de sesión: no disponibles; no estimarlos desde cuota.


## v0.31 — FinZon como contexto externo — 2026-10-02
Nueva copia desde v0.30 preservada. Servicio 8807, lanzador ABRIR_MRFRESH.bat y alias ABRIR_MRFRESH_V031.bat; pantalla /finzon enlazada desde oficina/investigación. Nueve herramientas de lectura autorizadas en Codex; el producto usa exclusivamente búsqueda de mercados, observación y noticias mediante Codex app-server. Sesión técnica efímera sin turno de IA, sin copiar tokens ni exportar datos privados de cartera. Requiere instalación y OAuth de Codex en este ordenador. GET no consulta al proveedor; actualización manual POST con token/origen, sin trabajadores de red al arrancar.

Cuatro catálogos reales y una observación BTC recibidos; caché separada data/finzon/context.json, procedencia, hash y recepción. Hora del precio no normalizada, sin sustituirla por recepción; caducidad de caché y alarma para aperturas de velas futuras. No alimenta órdenes, históricos, campañas ni comité. Fallos conservan datos antiguos identificados. Noticias no recibidas: PLAN_REQUIRED después de seis consultas gratuitas (una prueba inicial más cinco de integración). No se realizó depósito ni se amplió autorización. Informe ESTUDIO_FINZON_20261002.md: fuente auxiliar útil; cartera real no validada, pendientes costes, recuperación/claves, autorización aplicable y límite de consultas. Cuota de200/semana solo declaración del proveedor.

247 pruebas superadas:217 tests/ y30 core_v09. Seis nuevas prueban veto de herramientas fuera de lista, errores/cuota y datos inválidos, fechas futuras/no inferir hora, caché antigua y conservación ante fallo, actualización parcial y protección HTTP/origen/token. Pantalla inspeccionada en navegador. Evidencias en PRUEBAS_v031.md, pruebas_v031.log, pruebas_core_v031.log y FINZON_LIMITE.json. Preparación de ZIP por respaldo.py y restauración verificable; resultado final de archivo en registro del Escritorio.

Requisito persistente en AGENTS.md: al cerrar cada turno indicar si hace falta reabrir tarea/reiniciar Codex, guardar continuidad antes y no repetir OAuth. Estado actual: la integración del producto funciona mediante el cliente oficial sin reiniciar; catálogo directo de esta conversación aún sin FinZon, reabrir tarea si se desea cargarlo (reiniciar Codex solo si persiste).

OCT-01 sigue abierto. Base activa v0.31; siguiente: migrar con procedencia/idempotencia RSS y propuestas desde las versiones antiguas, sin sumar saldos. Automatización social de este turno registró una segunda propuesta en v0.21: drawdown móvil intradía, solo extracto de búsqueda, reviewed=false; apertura Facebook bloqueada, TikTok robots.txt, Instagram sin candidato verificable. Conservar ambas propuestas al conciliar; nueva evidencia research-inbox/revision_social_20261002_finzon_turno.json. No modificar la automatización para usar v0.31 antes de migrar.
