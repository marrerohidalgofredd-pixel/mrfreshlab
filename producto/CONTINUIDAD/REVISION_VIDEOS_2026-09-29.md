# Revisión del material para MRFRESHlab

29 de septiembre de 2026. Revisión del material encontrado en `C:/Users/marre/OneDrive/Desktop/videos para implementar a mrfreshlab`. Los originales se conservaron intactos. Esta lista propone trabajo; no significa que las funciones propuestas ya estén implementadas.

## Qué archivos hay realmente

| Archivo | Contenido comprobado | Alcance de revisión |
|---|---|---|
| NPEM1481.MP4 | Vídeo vertical HEVC/AAC, 93,37 segundos, 181 MB | Transcripción automática local del audio completo; 24 fotogramas separados por 4 segundos y capturas a resolución original de las pantallas clave. |
| SYEQ2299.MP4 | Imagen JPEG de 90 × 160 píxeles | Miniatura de un teléfono delante de un ordenador. No contiene vídeo ni audio; texto demasiado pequeño para reconstruir funciones. |
| TKKD8594.MP4 | Imagen JPEG de 90 × 160 píxeles | Miniatura de una oficina isométrica en un portátil. No contiene vídeo ni audio. |

No son tres vídeos completos. Para estudiar lo que se dice o sucede en los otros dos harán falta sus archivos originales de vídeo. Cambiarles la extensión no recuperará ese contenido. Las copias JPEG reconocibles están junto a este informe.

La transcripción usa Whisper local y puede equivocarse. Entre 00:21 y 00:28 reconoce de forma incierta algunos nombres de pruebas: no los convierto en requisitos. «Monte Carlo» sí aparece claramente en la transcripción. No se ha validado cada palabra mediante escucha humana. El muestreo visual permite reconocer vistas, pero no certificar todas las animaciones o transiciones breves. Se conserva `transcript.json` con tiempos y `inventory.json` con hashes.

## Vídeo NPEM1481: observaciones por tramo

| Tiempo | Lo visible | Lo que afirma la narración transcrita | Aplicación propuesta |
|---|---|---|---|
| 00:00–00:16 | Oficina isométrica, varios puestos, zonas con rótulos; cabecera con caída, RISK-ON y comité. Nombre visible: Trading Floor - Money Beast Capital. | Presenta un fondo gestionado automáticamente con IA y minería continua de estrategias. | Mantener la oficina como acceso al estado del sistema. Mostrar origen de datos, estado de riesgo y última actualización, sin deducir actividad de una animación. |
| 00:16–00:28 | Se desplaza la vista entre zonas de estrategias y pruebas. En las capturas se leen estrategias minadas, pruebas y minería AlgoMaker. | Las estrategias pasan por una sala de pruebas y controles de robustez; menciona Monte Carlo y otros términos de transcripción dudosa. | Introducir estados persistentes candidato → en pruebas → aprobado para PAPER/rechazado, con resultados y motivo. |
| 00:28–00:36 | La oficina conserva salas separadas y numerosos puestos; también se distinguen coberturas y opciones, arbitraje, equipo de datos y apoyo de traders. | Las estrategias que considera rentables pasan a la sala de traders. | Una promoción debe depender de criterios registrados, no solo de un beneficio positivo. Reservar salas de arbitraje/opciones hasta implementar datos y motor específicos. |
| 00:36–00:44 | Cambia a una aplicación rotulada AlgoMaker, con tarjetas Constructor, Indicadores, Optimización, Fábrica y banco/lista de estrategias. | Lo llama constructor de estrategias y programa institucional exclusivo. | Crear un catálogo y constructor limitado de reglas reproducibles. La exclusividad o carácter institucional son afirmaciones del narrador, no hechos comprobados. |
| 00:44–00:52 | Constructor con pestañas: datos, opciones de trading, bloques de construcción, ATM, gestión de capital, verificaciones cruzadas, clasificación y notas. Destinos visibles incluyen Bybit, MetaTrader 5 y Hyperliquid. | Dice que trabaja 24/7 creando estrategias rentables. | Separar datos, reglas, gestión y evaluación. Guardar configuraciones versionadas. Los destinos del vídeo no prueban conexiones activas ni justifican añadir conexiones reales ahora. |
| 00:52–01:02 | Ficha de resultados y tabla de estrategias, con cifras de rendimiento y otras métricas. | Presenta resultados como estrategias rentables aplicadas por el fondo. | Ficha con periodo, dataset, costes, operaciones, drawdown y resultados fuera de la ventana de desarrollo. No copiar cifras del vídeo como objetivos ni como evidencia de rentabilidad futura. |
| 01:02–01:20 | Pantalla de ejecución con Detener, Pausar, Flujo visual, Bancos del embudo, actividad del agente y resumen de configuración. La tabla inferior incluye campos de ganancia neta, retorno, relación retorno/drawdown, operaciones, factor de ganancia y drawdown. | Describe creación y selección continua de estrategias. | Cola de trabajos con progreso real, estado, reintentos, pausa y cancelación; cada trabajo debe apuntar a su informe. La nube de puntos puede ser ilustrativa, pero debe identificarse como tal. |
| 01:20–01:33 | Continúan resultados y actividad; termina con la marca del autor. | Repite que el fondo opera las estrategias seleccionadas como rentables. | Conservar historial de selección y descarte. No inferir custodia, auditoría, órdenes de mercado o conexión real a partir de esta grabación. |

### Detalles visuales aprovechables

Suelo claro con rótulos grandes, pasillos oscuros, acentos lima y salas delimitadas; puestos distribuidos por función; zonas de servidores separadas; cabecera de estado y controles inferiores de pausa/reanudación/bloqueo. La aplicación técnica usa paneles oscuros, tablas densas, pestañas y tarjetas de resumen. Podemos adoptar la organización y legibilidad manteniendo el estilo propio de MRFRESHlab, sin copiar su marca ni llenar puestos ficticios.

En la cabecera de la oficina se lee **«PAPEL realista - sin claves demo»**. Es evidencia de una etiqueta en pantalla, no una auditoría del sistema. No permite concluir que el fondo narrado esté operando dinero real. La grabación tampoco deja verificar matemáticas internas, acceso a brokers, origen de cifras ni rendimiento futuro.

## Comparación con nuestro estado comprobado

| Capacidad | MRFRESHlab v0.17 | Próximo cambio útil |
|---|---|---|
| Oficina y salas reservadas | Oficina 3D, diez departamentos y salas ligadas a informes/capacidades locales. | Eventos del ciclo visibles en las salas, con contexto HISTÓRICO PAPER separado del estado local. |
| Laboratorio | Cuatro reglas, ventanas desarrollo/evaluación 70/30 y dos escenarios de costes: 16 comparaciones. | Catálogo persistente de candidatos y registro de todos los ensayos. No presentar la división actual como walk-forward completo. |
| Constructor/minería | Reglas fijas; no generador continuo de estrategias. | Constructor acotado de parámetros, identificadores estables, límites de ensayos y reproducibilidad. |
| Robustez | Costes, stops, separación temporal básica y pruebas del software. | Informe separado de sensibilidad, periodos fuera de muestra y remuestreo reproducible. Pasar pruebas del software no demuestra rentabilidad de una estrategia. |
| Council y Riesgo | Implementados; replay con cinco reglas técnicas correlacionadas y veto de Riesgo. | Vincular la versión de estrategia aprobada para PAPER con cada decisión. No llamarlas cinco agentes IA independientes. |
| Ejecución y cuentas | Ledger PAPER, grupos de cuentas y replay separados. Tradesyncer es una referencia manual. | Conciliación explícita antes de cualquier futura unificación; no mezclar saldos. |
| Experiencia | Resultados por operación en el replay; no aprendizaje automático. | Comparar estrategia/versiones y distinguir observación, hipótesis y cambio aprobado. |
| Automatización | n8n 2.41.3 instalado; flujo manual importado y probado contra /api/cycle. | Supervisar trabajos con límites y sin duplicados. No hay minería 24/7 ni órdenes automáticas configuradas. |

## Lista priorizada para implementar

| ID | Prioridad | Entrega propuesta | Condición de terminado |
|---|---|---|---|
| V01 | 1 | Catálogo de estrategias | Cada estrategia tiene ID, versión, reglas, parámetros, dataset/hash, periodo, estado e historial. Recargar no pierde datos. |
| V02 | 1 | Estados de evaluación | Candidato, en prueba, rechazado, aprobado para PAPER, pausado y retirado; transición y motivo registrados. Ningún resultado aislado habilita operativa real. |
| V03 | 1 | Ficha de evidencia | Muestra operaciones, costes, drawdown, retorno y ventana de cálculo; datos ausentes aparecen como pendientes. Vinculada al experimento original. |
| V04 | 1 | Oficina conectada a trabajos | Laboratorio muestra trabajos reales; Riesgo muestra veto/aprobación; ejecución muestra operaciones simuladas; experiencia muestra cierres. Eventos sin duplicar y contexto histórico visible. |
| V05 | 2 | Cola persistente | Iniciar, pausar, cancelar, reanudar y registrar errores; progreso basado en trabajo completado, con control de concurrencia. |
| V06 | 2 | Generador limitado | Variaciones explícitas de reglas existentes, con semillas y presupuesto; registra candidatos fallidos y evita duplicados. No generación ilimitada en segundo plano. |
| V07 | 2 | Robustez ampliada | Ventanas temporales repetidas, costes adversos y sensibilidad de parámetros; informes reproducibles. Criterios definidos antes de seleccionar resultados. |
| V08 | 2 | Monte Carlo de diagnóstico | Distribuciones y supuestos identificados, semilla guardada; no convertir una simulación en garantía ni en aprobación única. |
| V09 | 2 | n8n como supervisor | Comprueba salud y trabajos, conserva resultado y reintenta sin duplicar. El motor de MRFRESHlab mantiene decisiones y límites. |
| V10 | 3 | Mejoras de oficina | Distribución más legible, rótulos de suelo, monitores y actividad por estados; accesibilidad y pausa de animación. |
| V11 | 3 | Multiactivo y diversificación | Solo después de disponer de datasets y comparaciones suficientes; mostrar exposición conjunta y fuentes. |
| V12 | Posterior | Arbitraje, opciones y conectores | Mantener espacios reservados hasta especificar datos, motor y validación. Ninguna conexión activa inferida del vídeo. |

La siguiente entrega razonable empieza por V01–V04: da estructura a las estrategias y hace que la oficina represente actividad comprobable. Después se añade la cola y la generación controlada. Esta revisión no cambia la estrategia ni habilita operaciones.

## Pendiente del material

Recuperar los originales de SYEQ2299 y TKKD8594 si eran vídeos. Los archivos actuales solo contienen miniaturas de 90 × 160; no hay audio o fotogramas adicionales que analizar. No hace falta volver a enviar NPEM1481: ya está inventariado y revisado.
