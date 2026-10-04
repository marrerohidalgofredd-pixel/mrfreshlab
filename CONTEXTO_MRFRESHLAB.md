# MRFRESHlab — contexto contrastado

> Para retomar después de recargar el contexto: leer primero [PENDIENTES_PARA_OPERAR_EN_REAL.md](PENDIENTES_PARA_OPERAR_EN_REAL.md). Es la lista maestra actualizable, con IDs, criterios de cierre, estudio del oro y puerta de activación real. Las notas de abajo son históricas y no deben reabrir tareas ya completadas.

Actualizado: 29 de septiembre de 2026. Revisión de conversaciones y archivos; no se modificó el proyecto ni se ejecutaron nuevas pruebas.

## Base comprobada

- Entrega instalada: `C:/Users/marre/OneDrive/Desktop/Mrfresh_Trading_Floor_v0.13`.
- Archivo histórico: `C:/Users/marre/OneDrive/Desktop/mrfreshlab`.
- Trabajo anterior: `C:/Users/marre/Documents/Codex/2026-09-29/referenced-chatgpt-conversation-this-is-an-2/work`.
- v0.13 integra núcleo de cálculo v0.9, Council/Risk/Trade Intent y memoria v0.11, oficina provisional v0.12, investigación local y respaldos.
- Sus documentos registran 39 pruebas de integración/respaldo y 30 del núcleo. Son resultados anteriores, no repetidos en esta revisión.
- `entradas` de la instalación contiene únicamente LEEME.md: faltan datasets para alimentar los departamentos.
- research_bridge.py confirma análisis parciales sin votos direccionales automáticos ni confianza calibrada. Política de señales NOT_CONFIGURED.
- Mantener PAPER_ONLY, fuentes local/demo separadas y datos originales preservados.

## Trabajo interrumpido

Existe `work/Mrfresh_Trading_Floor_v0.14/research_lab.py` en el trabajo anterior. La última sesión terminó por límite de uso tras añadir ese archivo. Es un borrador, no una entrega validada.

El laboratorio propone comparar tendencia, ruptura, reversión y combinación sobre BTC histórico recuperado, con costes, deslizamiento y ventanas de desarrollo/evaluación. No equivale a la comparación pendiente de diez acciones. Los datos ya se utilizaron antes: la evaluación no es un conjunto nunca visto. No hay evidencia revisada de pruebas nuevas o empaquetado de v0.14.

## Rama reciente de ejecución

La conversación «Implementación de Tradesyncer en MRFRESH» afirma haber creado una v0.12 Execution & Accounts con ExecutionRouter, PaperExecutor, estructuras Binance/MT5/Futures, cuentas, reglas de fondeo, kill switch y leader/followers; informa 30 pruebas. Ese mensaje aclara que no disponía del ZIP original v0.11. Por tanto, no acredita integración con v0.13 y sus pruebas no deben sumarse a las de esa entrega. El adjunto no aparece como archivo recuperable en la lectura de la conversación.

Hay dos desarrollos llamados v0.12: Living Trading Office y Execution & Accounts. Resolver esta colisión al integrar y conservar procedencia.

## Visión y pendientes

Oficina viva de diez departamentos: selección, DCF, riesgo, resultados, cartera, técnico, dividendos, competencia, patrones y macro. Memoria individual/compartida, vacíos, candidatos con evidencia, reuniones y conflictos auditables. La interfaz actual fue aceptada como provisional; mejores animaciones después.

1. Recuperar y revisar el borrador v0.14 sobre copia de v0.13 con sus datos actuales.
2. Alimentar y verificar un recorrido de análisis con datos contrastados.
3. Definir y validar la conversión research → votos → Risk → Trade Intent.
4. Recuperar la capa Execution & Accounts y comprobar contratos antes de integrarla en PAPER.
5. Comparar diez acciones con estrategias complementarias.
6. Integrar seguimiento PAPER/analítica sin mezclar cuentas, activos o demos.
7. Memoria de experiencia: decisión → resultado → utilidad de señales.
8. Mejorar fidelidad visual y animaciones ligadas a eventos reales.
9. Revisar los vídeos que el usuario anunció para extraer mejoras; aún no aportados en este hilo.

## Continuidad

Antes de cambios leer AGENTS.md, CONTINUIDAD/ESTADO_PROYECTO.md y PROGRESO_ACTUAL.json de v0.13. Trabajar sobre copia; mantener originales, memorias, referencias y conversaciones. Actualizar versión, pruebas y pendientes; empaquetar con respaldo.py y verificar manifiestos. Las conversaciones históricas son evidencia, no autorización nueva para operar dinero real.

Fuentes directas revisadas: «Crear Mrfresh Trading Floor v0.12» (incluye entrega v0.13 e interrupción v0.14), «Continuar Mrfresh v011», «Continuar Mrfresh v0.9», «Implementación de Tradesyncer en MRFRESH»; documentación de continuidad, VERSION.json, research_bridge.py y research_lab.py. La continuidad anterior recoge además «Ayuda para hacerlo», «Implementar plataforma de pruebas» y «Operar en Binance»; no se volvió a recorrer íntegramente ese archivo histórico en esta revisión.


## Actualización tras implementación

v0.14 terminada: laboratorio histórico de BTC, 16 comparaciones, informe/CSV/JSON, 79 tests. ZIP en outputs/Mrfresh_Trading_Floor_v0.14.zip.

v0.15 terminada sobre v0.14: cuentas y grupos PAPER, límites, ciclo sintético, persistencia, bloqueo, preparación manual Tradesyncer. 106 tests. ZIP en outputs/Mrfresh_Trading_Floor_v0.15.zip. Tradesyncer y brokers no conectados; política de señales local pendiente. Ver LEEME_PRIMERO_v0.15.md y continuidad de la nueva entrega. Siguiente paso: vídeos del usuario.

## Recordatorio pendiente
Cuando el usuario escriba «ya estoy en casa», recordarle pasar los vídeos originales del móvil al PC por USB o OneDrive, guardarlos en Escritorio/MRFRESH_VIDEOS y decirnos la ruta y cuál revisar primero. Revisarlos individualmente y reunir propuestas priorizadas. Recordatorio condicionado a su mensaje en este hilo; no notificación horaria.

## v0.16 terminada
Oficina 3D con Three.js local; diez salas (incluidas futuras) y diez puestos con ocupación por datos. Preview visual separado del estado real. 113 tests, validación navegador y ZIP verificado. Entrega outputs/Mrfresh_Trading_Floor_v0.16.zip. Recordar vídeos cuando el usuario escriba «ya estoy en casa».

## v0.17 — circuito PAPER histórico terminado
Panel /ciclo con reglas técnicas, Council, Riesgo, ejecución histórica y experiencias persistentes, separado de cuentas y datos actuales. 124 pruebas y navegador comprobados; ZIP outputs/Mrfresh_Trading_Floor_v0.17.zip verificado. n8n preparado en n8n/, NO instalado por restricción de descarga y falta de Docker; flujo NO probado. Animación del ciclo en oficina pendiente. Vídeos cuando diga «ya estoy en casa».
Sesión v0.17 abierta en http://127.0.0.1:8780/ciclo (PID 13588 al arrancar); 8765 responde versión 0.16, conservada. El flujo n8n preparado apunta por defecto a 8765: ajustar a 8780 si se mantiene esta convivencia.
2026-09-29: acceso de descarga autorizado para este turno. Descarga oficial n8n 2.41.3 completada mediante ejecución escalada; hash SHA1 comparado con npm. Archivo downloads/n8n-2.41.3.tgz. n8n aún NO instalado; faltan dependencias. La concesión de red no es un desbloqueo global permanente.
n8n terminado: 2.41.3 instalado en n8n-local mediante npm local, Node24.19.0. sqlite3/isolated-vm preparados. Flujo mrfreshPaperStatus importado y ejecutado con status success contra 127.0.0.1:8780/api/cycle. Servidor localhost:5678 healthz ok; cuenta propietario pendiente de completar por usuario. PID al arrancar 23456. No Docker, no autoarranque, sin órdenes ni mensajes. Material encontrado: OneDrive/Desktop/videos para implementar a mrfreshlab, un vídeo de 93.37s y dos JPEG 90x160 con extensión MP4. Revisión en video-review.
Revision completada del material disponible: video-review/REVISION_Y_PLAN.md; transcripcion local y capturas con tiempos. NPEM1481 revisado; SYEQ2299 y TKKD8594 son miniaturas JPEG 90x160 y faltan sus originales si eran videos. Prioridad propuesta V01-V04: catalogo, estados de evaluacion, ficha de evidencia, eventos en oficina. No implementados por esta revision. n8n cuenta propietario ya configurada segun registro; UI muestra login, no se tocaron credenciales.

## v0.18 terminada — 30 septiembre
Catálogo de estrategias, evaluación de evidencia, estados e historial persistentes. Oficina con contexto histórico PAPER separado y selección de salas por eventos. 136 tests y navegador comprobados. outputs/Mrfresh_Trading_Floor_v0.18.zip verificado. Puerto8781. n8n permanece conectado a v17:8780. Próximo: cola y generación acotada/robustez. Otros dos vídeos son miniaturas y siguen pendientes sin bloquear trabajo.

## v0.19 terminada
Cola SQLite, lote acotado 12 variantes/48 simulaciones, pausa/reanudación/cancelación y resultados reproducibles. 147 pruebas y navegador. ZIP verificado outputs/Mrfresh_Trading_Floor_v0.19.zip. Puerto8783. No promoción automática ni órdenes; n8n sigue leyendo v17. Próximo: robustez y promoción explícita al catálogo.

## v0.20 terminada
Robustez: 3 ventanas, costes adversos, bootstrap diagnóstico 200 muestras; incorporación explícita al catálogo como candidata con motivo y sin duplicados. Controles adicionales bloquean aprobación ante fallos. 156 pruebas y navegador, ZIP verificado. Puerto8785. Pendiente evidencia exportable y conexión controlada a ejecución PAPER; datos independientes. n8n sin cambios.

## v0.21 terminada
Sala Investigación y Estudio, dos roles, tres mercados; RSS cada 5 minutos; búsqueda social heartbeat cada 6 horas (investigaci-n-social-mrfreshlab), acceso público limitado sin APIs sociales. Propuestas revisadas compatibles → backtest BTC → robustez → catálogo/comité por reglas → revisión humana → expediente real bloqueado. 167 pruebas + navegador y RSS, copia verificada. Puerto 8787. No propuestas ficticias en producción. Pendientes: otros datos, nuevas reglas, vídeos accesibles, PAPER con datos actuales y gate real. Detalles en CONTINUIDAD/PRUEBAS_v021.md.

## Lista maestra de pendientes — 30 septiembre 2026
Creada PENDIENTES_PARA_OPERAR_EN_REAL.md a petición del usuario: conservar entre sesiones y marcar tareas solo con evidencia. AGENTS.md del espacio exige leerla y actualizarla. Incluye oro (vehículos separados), otros mercados, datos independientes, investigación, validación, PAPER actual, bróker, Tradesyncer, operación y autorización de piloto real. La próxima acción propuesta es A-01/A-03 y estudio ORO-01; no activa dinero real.

## Primer avance de la lista — 30 septiembre 2026
A-03 completado documentalmente: estudios/PROTOCOLO_EVALUACION_v1.md congelado con hash; criterios previos, datos independientes, costes, muestra, estabilidad y evidencia insuficiente. No cambia motor v0.21 ni aprueba estrategias. ORO-01 parcial: comparación oficial CFD/futuros/ETC en estudios/ORO_COMPARATIVA_v1.md, falta elegir vehículo. D-01 parcial: plantilla no ejecutable. Pregunta A-01 enviada sobre prioridad BTC/oro/índices; pendiente de respuesta. Próximo: delimitar instrumento/proveedor y manifiesto de datos, sin tocar dinero real.

## v0.22 — V-01 completado
Exportación autónoma por experimento: código/datos/configuración, operaciones/curvas/señales y revisiones; reproduce cuatro escenarios y contrasta métricas guardadas. 173 pruebas y ZIP descargado reproducido offline (300 cierres entre escenarios). Puerto8789. No aplica A-03 ni activa real. Social continúa en v21:8787 y n8n en v17:8780; bases copiadas al crear entrega, sin sincronización de cambios posteriores. Pendiente unificación de servicios, elección de instrumento/datos y V-02.

## Preferencias y presupuesto — 30 septiembre 2026
Usuario reside en España, sin cuenta; BTC prioritario, software también oro/índices. Dispone de 50 EUR y aspira a 250 para fondeo, sin garantía ni autorización de pérdida. Interés LLC: no ahorro automático, estudiar con asesor fiscal antes de constituir. Ver estudios/PERFIL_Y_VIABILIDAD_INICIAL.md. A-01/A-02 siguen parciales; F-01/F-02 añadidos. Pendiente nombre/enlace de firma y pérdida máxima aceptada/si capital prescindible. No abrir cuentas ni activar real.

## Aclaración del usuario — 2026-09-30
Los 50 EUR no afectan gastos esenciales, pero son todo el presupuesto del proyecto por ahora. El usuario indica pérdida total máxima de 5 EUR; se le aclara que equivale al 10% del capital inicial, no al 1% (0,50 EUR). Referencia de planificación: importe explícito de 5 EUR en total, no por operación ni por cuenta. No aumentar ni reiniciar este presupuesto de pérdida automáticamente. Falta concretar contabilidad de costes/pérdidas abiertas y los límites por operación/día antes de activar. No constituye autorización de órdenes reales. A-02 permanece parcial.
El usuario aportará nuevos vídeos de ideas y empresas de fondeo; retomar su revisión cuando indique que están disponibles, sin dar por recibidos nuevos archivos ni volver a pedir el vídeo NPEM1481 ya estudiado.

## v0.23 — presupuesto en simulación
Pantalla /presupuesto puerto8791. 50 EUR inicial, límite total 5 EUR, costes/mínimos/redondeo y riesgo reservado. Bloquea escenarios cuyo historial alcanza45 aunque recupere. No persiste entre escenarios ni enlaza cuentas/ejecutor; ejemplos ficticios, riesgo por operación sin acordar. 185 pruebas y navegador. A-02/F-02 parciales, no tachadas. Social8787/n8n8780 sin cambios, consolidación pendiente. Esperar vídeos/firma y proveedor para viabilidad real.

## Límite por operación — 2026-09-30
Usuario: «Límite de operación de hasta el 1 por ciento». Interpretado en el contexto como presupuesto máximo de pérdida por operación, no tamaño nominal de posición. Con capital 50 EUR, equivale a 0,50 EUR, incluidos costes modelados. Se conserva el límite total de 5 EUR y se deberá respetar el menor entre límite individual y presupuesto total restante después de reservas. No implica autorizar operaciones reales ni garantizar el precio del stop. Falta concretar la base del porcentaje cuando cambie el capital (inicial o equity actual), límites diarios/semanales y exposición. La v0.23 conserva el campo hipotético editable; aún no impone esta regla del 1% automáticamente. Próximo cambio de producto: incorporarla y probarla en nueva copia, sin sobrescribir v0.23.

## v0.24 — límite 1% aplicado en simulador
Puerto8793. min(solicitado,1% de min(50,equity),riesgo agregado restante), costes incluidos. Techo0,50 EUR, baja con pérdidas; no sube con ganancias.190 pruebas+navegador. A-02/F-02 aún parciales, sin cuenta real, bloqueo solo por historial suministrado. Social8787/n8n8780, consolidación pendiente.

## Nuevo material revisado — 2026-09-30
Carpeta actualizada de OneDrive/Desktop/videos para implementar a mrfreshlab: seis MP4 completos revisados mediante transcripción local y muestreo cada 5 s, cuatro miniaturas y REVISAR.txt. Informe video-review/update-2026-09-30/REVISION_Y_PLAN.md; evidencia por V01–V06. No volver a pedir esos seis vídeos. Para las cuatro miniaturas faltan contenidos completos. No se confirmó equivalencia con antiguos SYEQ/TKKD. For Traders no compatible con autonomía según norma oficial; FTMO Futures automatización condicionada, suscripciones fuera del presupuesto. Calculadora inaccesible timeout/403; Vibe-Trading solo referencia documental, no instalado/auditado. VID-REV-01 tachado con alcance; propuestas pendientes registradas en lista canónica. Siguiente: V-02/V-03 y especificar candidata Nasdaq; producto sigue v0.24 PAPER_ONLY, sin nuevas pruebas del software ni compras.

## v0.25 — validación temporal de desarrollo
/validacion puerto8795; temporal_validation.py planifica 48 meses y cuatro etapas expansivas de desarrollo, selecciona usando solo pasado y cierra posiciones entre ventanas. Histórico363d insuficiente: ninguna etapa ni final calculado sobre datos actuales. 202 pruebas y navegador. V-02A completado, V-02/V-03/VID-VAL-01 parciales. Falta registro persistente de campañas/intentos/accesos, datos independientes, costes y aplicación completa A-03. No purga genérica ML ni aprobación de estrategias. Producto PAPER_ONLY, límite simulado 1% y 5 EUR preservado. Social8787/n8n8780 sin cambios. Siguiente: campañas y control de evaluación final; datos documentados.

## v0.26 — campañas persistentes
/campanas puerto8797. campaigns.py +data/campaigns.db:12 configuraciones máximas fijadas, desarrollo/validación auditados, finalista congelada y final único consumido incluso ante fallo/interrupción. Concurrencia y repetición cubiertas; periodo final solapado del mismo instrumento bloqueado entre campañas de esta base. Control de aplicación, no aislamiento de archivos; independencia sigue siendo declaración no certificada. Ensayos antiguos no importados; bases/versiones separadas.216 pruebas+navegador; V-03A terminado, V-02/V-03 parciales. Campaña BTC actual 11405445739642328a411bfb65bc28d9 INSUFFICIENT,363d reutilizados,0 ensayos. Sin aprobación ni órdenes reales. Siguiente: procedencia/uso previo verificable de datos, costes/instrumento y criterios restantes A-03. Social8787/n8n8780 sin cambios.

## v0.27 — histórico BTC48 meses
/historico puerto8799. Descarga/auditoría terminada:2022-09 a2026-08,35.063 velas spotBTCUSDT1h,48checksums oficiales. data/history/BTCUSDT_1h_2022-09_2026-08 contiene originales,normalizado,manifest eINFORME. Falta hora2023-03-24 13–14UTC y cierreprevio anticipado, confirmados REST; no relleno. Motor actual rechaza huecos: D-05 siguiente, no fuente automática ni campaña nueva. Las8.712 antiguas coinciden; finalyausado,D-03 abierto.222 pruebas+navegador,backupverificado. D-02-BTC-01 tachado solo adquisición/auditoría. Siguiente mercado oro según prioridad, definir vehículo antes de dataset. PAPER_ONLY. Social8787/n8n8780 sin cambios.

## v0.28 — interrupciones históricas
/interrupciones puerto8801. research_gap.py separado: posición abierta en interrupción detiene con métricas finales nulas; plano requiere101 barras completas consecutivas. No relleno ni cierre anticipado usando futuro. gap_report.py registra4 diagnósticos2022-09/2024-08: tendencia incompleta,3 diagnósticos terminados; ninguna aprobación.230 pruebas+navegador. D-05-BTC-01 tachado, D-05 general parcial. Datos/motor/campañas originales intactos; falta integrar política en campañas/protocolo, datos actuales y D-03. Social8787/n8n8780 sin cambios. Siguiente: integración y estudio oro con vehículo elegido.

## v0.29 — interrupciones integradas en campañas
/campanas puerto8803. campaign_gap.py política GAP_DIAGNOSTIC_V1, fechas reales con bisect,4 plantillas fijas del ampliado. Campaigns.run guarda INCOMPLETE y bloquea validación; freeze/final bloqueados para toda campaña diagnóstica. Campaña 0cc4d91ca7c24a94a00120aa65a606ea repite integración sobre desarrollo conocido, no evidencia independiente: tendencia incompleta y3 terminadas,0validación/0final.236 pruebas+HTTP+navegador. D-05-BTC-02 tachado, D-05 general/D-03/A-03 pendientes. Campañas anteriores legibles sin reescribir manifiestos; código cambiado queda solo lectura. Siguiente: estudio oro con vehículo/fuente definidos. PAPER_ONLY, social8787/n8n8780 sin cambios.


## Oro piloto 1 — 2026-10-01
Estudio separado `estudios/oro-piloto-1/LEEME.md`; producto vigente v0.29 conservado. Fuente provisional de investigación Dukascopy XAU/USD: exportador web gratuito comprobado, sin cuenta ni pago. CSV BID/ASK 21–25 septiembre 2026, 113 filas por lado, auditoría estructural reproducida, cuatro controles negativos; originales y hashes preservados. Siete horas ausentes compatibles con horario oficial de verano/cierre semanal, sin relleno ni calendario general implementado. Muestra ya inspeccionada, desarrollo/QA, nunca final independiente. ORO-FUENTE-01 tachado; ORO-01/02 siguen pendientes. No asumir costes/unidades/volumen, no conectar motor BTC ni lanzar pruebas de rentabilidad. Siguiente: ficha y calendario con DST/festivos, fijar particiones antes de descarga amplia, luego adaptador en nueva versión. AWS Requester Pays descartado para este piloto sin presupuesto. Respaldo documental outputs/MRFRESHlab_oro-piloto-1_2026-10-01.zip.
Heartbeat social: propuesta e8f2bad1b1bba7f1a3d5d978fe6200e3f75c7bc22ea54242685865cd22c0268b en v0.21: triple confirmación BTC, texto indexado Facebook; no vídeo examinado, no estrategia aprobada. Sigue separación de bases social8787/producto8803.


## Oro piloto 2 — 2026-10-01
`estudios/oro-piloto-2/LEEME.md`: auditor de intervalos UTC, ocho tests; distingue desconocidos, cierres provisionales/verificados, barras contradictorias y sesiones parciales. En muestra piloto1:113 presentes con calendario no verificado y7 ausencias compatibles por cara. Ningún calendario histórico completo certificado; no asumir DST estadounidense sin evidencia del proveedor. Ficha de referencia registra mínimo1onza y MT4 lote100onzas publicados, sin trasladarlo a configuración de cuenta. Volumen CSV/tick/costes pendientes. data_plan.json congela desarrollo2022-09/2024-09,validación2024-09/2025-09,final2025-09/2026-09 (extremos finales excluidos). Muestra QA fuera; final no descargado, independencia no certificada. ORO-CAL-BASE-01 tachado solo infraestructura. Siguiente: verificar calendario septiembre2022 y descargar primer bloque BID/ASK de desarrollo por vía gratuita; luego ampliar. Producto v0.29 y originales conservados, no backtests. Respaldo outputs/MRFRESHlab_oro-piloto-2_2026-10-01.zip incluye piloto1 y continuidad fechada.


## Oro piloto 3 — 2026-10-01
`estudios/oro-piloto-3/LEEME.md`: septiembre2022 adquirido vía UI gratuita Dukascopy,502BID+502ASK, originales y hashes guardados. Auditoría sin errores estructurales;720horas=502presentes+216ausentes compatibles horario verano+2ausentes desconocidas el2022-09-05 19/20UTC. Hay barras17/18UTC ese día, por lo que no se aplica retroactivamente regla genérica actual de festivos. Aviso histórico específico no localizado; calendario no certificado, no backtest. Cuatro pruebas nuevas del mes+ocho del calendario superadas. ORO-DATOS-202209 tachado solo adquisición/auditoría. Producto v0.29 intacto; final sin descargar. Siguiente: resolver aviso5septiembre y continuar octubre2022 desarrollo con revisión horaria. Scripts dependen de piloto2/calendar_audit.py; respaldo outputs/MRFRESHlab_oro-piloto-3_2026-10-01.zip incluye pilotos1/2/3 y continuidad fechada.


## Oro piloto 4 — 2026-10-01
`estudios/oro-piloto-4/LEEME.md`: octubre2022 descargado vía UI gratuita,485BID+485ASK;744horas=485presentes+259ausencias compatibles horario verano provisional. Sin otras ausencias, sin relleno; calendario no certificado.31oct21UTC ausente/22UTC presente: no aplicar automáticamente DST europeo.12comprobaciones superadas. Septiembre+octubre=987filas por cara, originales separados; dos huecos5sept siguen sin aclarar. ORO-DATOS-202210 tachado solo adquisición/auditoría. Siguiente noviembre2022+cambio estacional y avisos. Producto v0.29 intacto; final no descargado; sin backtests. Respaldo outputs/MRFRESHlab_oro-piloto-4_2026-10-01.zip incluye pilotos1–4 y continuidad.


## Oro piloto 5 — 2026-10-01
`estudios/oro-piloto-5/LEEME.md`: noviembre2022 adquirido,500BID+500ASK;720horas=500presentes+215ausencias regulares compatibles+5desconocidas24nov20/21UTC,25nov19/20/21UTC. Aviso oficial4nov verifica transición6nov a horario invierno/liquidación22GMT; comparador cambia21→22 y conserva calendario general provisional. Aviso marzo2022 con año inconsistente no se usa para certificar marzo.12comprobaciones superadas. Acumulado septiembre–noviembre1487filas por cara. ORO-DATOS-202211 tachado solo adquisición/auditoría; sin backtest/final. Siguiente diciembre2022/cierres navideños y resolver avisos24/25nov,5sept. Producto v0.29 intacto. Respaldo outputs/MRFRESHlab_oro-piloto-5_2026-10-01.zip incluye pilotos1–5 y continuidad.

## Plan de octubre — 2026-10-01
Usuario confirma que no continuó en OpenCode y pide que Codex retome MRFRESHlab. Objetivo de software al 31 octubre; proveedores OmniRoute pausados. PLAN_OCTUBRE_2026.md y ESTADO_OCTUBRE_2026.json registran ocho bloques, 100–175 mil tokens estimados con reserva, sin contador exacto disponible. A-03 exige 90 días/30 cierres tras aprobación PAPER: no se promete real ni ingresos en octubre. Base v0.29 y oro-piloto-5 intactos. Siguiente OCT-01: consolidar arranque/servicios/bases antes de captura y PAPER actual. Plan creado; ninguna implementación nueva ni nuevas pruebas de producto.


## Primera entrega OCT-01 — v0.30 — 2026-10-01
Base de desarrollo vigente: Mrfresh_Trading_Floor_v0.30. Servicio local http://127.0.0.1:8805/; identidad y rutas en /sistema. Lanzador ABRIR_MRFRESH.bat con bloqueo de instancia, reserva previa de puerto y respaldo verificado. Los alias BAT de esta copia conducen a la misma versión. No repite tests ni recalcula laboratorio en cada apertura. Trabajadores históricos y RSS deshabilitados por defecto.

241 pruebas superadas (211 tests/ +30 core_v09). Cinco nuevas prueban bloqueo/liberación, puerto ocupado sin crear bases, identidad/HTTP/cola, restauración con preservación de filas y rechazo de corrupción/destino existente/rutas inseguras. Logs pruebas_v030.log y pruebas_core_v030.log. Respaldo completo restaurado en ../verificacion_v030_20261001; hashes y SQLite verificados; servidor restaurado inicializado en puerto efímero y cerrado. Instancia final 8805 responde; intento duplicado 8806 rechazado. Oficina y /sistema inspeccionados en navegador.

Inventario: CONTINUIDAD/INVENTARIO_v030.json; 24 snapshots de bases anteriores preservados por SQLite. Orígenes v0.17:8780, v0.21:8787, v0.29:8803 conservados. Copia consistente por base, no instantánea transaccional global; no se mezclan saldos/historiales. n8n y búsqueda social siguen pendientes de reconciliación. OCT-01 EN CURSO; S-01/S-04/P-02 no se dan por completos.

Siguiente acción: comparar registros pendientes/activos entre versiones, definir qué historial se conserva como archivo y qué se importa con procedencia; probar coherencia y cambio de lectores antes de retirar servidores anteriores. Después OCT-02, captura BTC actual. Mantener oro-piloto-5 y final reservado. PAPER_ONLY; sin bróker ni órdenes reales. Tokens exactos de sesión: no disponibles; no estimarlos desde cuota.

## Archivo permanente de versiones — instrucción del usuario 2026-10-01
Cada nuevo descargable de MRFRESHlab debe copiarse, verificarse y registrarse antes de dar la entrega por terminada en C:/Users/marre/OneDrive/Desktop/mrfreshlab (Escritorio/mrfreshlab). No basta con ofrecer un enlace. Conservar ZIP anteriores y no sobrescribir contenidos diferentes. Ejecutar guardar_versiones_escritorio.py del proyecto canónico con la ruta del ZIP final; comprobar REGISTRO_VERSIONES.json y REGISTRO_VERSIONES.md. Esta es la carpeta de archivo; el desarrollo sigue en la carpeta canónica de Documents/Codex. No requiere una tarea programada: forma parte de cada entrega futura.
Archivo inicial verificado: 25 versiones; 19 ZIP añadidos a los 6 existentes. Numeraciones no localizadas: 0.5, 0.6, 0.7, 0.8 y 0.10; no se afirma que se publicaran. v0.30 incluida. Registro con origen, tamaño, fecha y SHA-256.

Aclaración del usuario: no descargó v0.5, v0.6, v0.7, v0.8 ni v0.10; confirma que v0.11 contiene todo lo anterior. No recuperar esas versiones ni tratarlas como pendientes. Registro del escritorio actualizado; esta cobertura procede de su confirmación.

OpenCode preparado por petición del usuario: sesión MRFRESHlab actual — v0.30 — IA gratuita en localhost:4096, carpeta canónica y RELEVO_OPENCODE.md. LongCat gratuito por defecto; Big Pickle y LongCat respondieron con coste 0. Ocho modelos gratuitos permitidos, otros seis sin prueba individual. Acceso del escritorio actualizado. No hay fallback automático entre proveedores verificado; OmniRoute no se usa en esta ruta. No modificar proyecto simultáneamente desde ambas herramientas. Ver OPENCODE_LISTO.md.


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
