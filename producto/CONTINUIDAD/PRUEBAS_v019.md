# v0.19 — Cola y variantes acotadas

30 septiembre 2026. Cola SQLite de experimentos históricos y panel /experimentos. Lote determinista de 12 variantes: cuatro reglas heredadas × stop ATR 1.5/2/2.5. Cada variante produce cuatro simulaciones nuevas: desarrollo/evaluación y costes base/altos. Total 48 comparaciones por lote. No crea nuevas reglas de entrada ni usa IA generativa.

Crear lote no lo ejecuta; iniciar/reanudar activa un trabajador del servidor. Pausar detiene entre variantes. Cancelar deja terminales los pendientes y conserva calculados. Repetir Crear no recupera cancelados ni duplica variantes. Los errores se conservan como FAILED; no hay reintentos automáticos. Para otra configuración se requiere una versión explícita del generador.

Cada variante se calcula y guarda atómicamente. Un corte revierte esa variante, que queda pendiente para recalcular al reanudar; no se presenta como completada ni se contabiliza un intento no confirmado. Las peticiones concurrentes se serializan. El arranque pausa la cola. Mientras una variante se calcula, su fila conserva Pendiente hasta confirmar el resultado; la cabecera indica Cola en marcha. El control puede esperar a que termine la variante actual. Worker daemon unido al cierre del servidor; no servicio de Windows, ni actividad al cerrar la aplicación.

Se guardan configuración, hashes de datos y motor, estado, intentos confirmados, error y métricas de las cuatro ventanas/escenarios. No se exporta en esta versión el detalle operación a operación de los nuevos experimentos; sí se conserva la configuración necesaria para reproducirlo. Los resultados no se incorporan automáticamente al catálogo ni al ejecutor. Todas las variantes se muestran, incluidos resultados negativos. Histórico usado antes: no holdout virgen, sin garantía de rentabilidad.

147 pruebas: 117 tests/ y 30 core_v09. Once nuevas cubren deduplicación/límite, pausa/reinicio, cancelación, reproducibilidad, error conservado, concurrencia, pausa de arranque, fin de lote, cambio de fuente, rollback de interrupción y API protegida sin avanzar el replay. Navegador Edge: lote completo de 12/48, cuatro resultados por ficha, recarga persistente, deduplicación, móvil sin desbordamiento y sin errores JS. Capturas revisadas. Datos de pruebas temporales; las entregas anteriores se conservan.

Abrir ABRIR_MRFRESH_V019.bat; puerto 8783. La cola nueva se entrega vacía. n8n permanece fuera del paquete y su flujo original continúa apuntando a v0.17:8780. No se cambió la cuenta ni las credenciales de n8n.

Pendiente: robustez ampliada/Monte Carlo, promoción explícita de resultados al catálogo con evidencias completas, conexión controlada a ejecución, más datos y reglas generadoras, visualización del trabajador en la oficina. La oficina conserva los contextos de v0.18; la actividad de la cola se ve en el panel Experimentos. Vídeos originales de las dos miniaturas pendientes sin bloquear trabajo. PAPER_ONLY.
