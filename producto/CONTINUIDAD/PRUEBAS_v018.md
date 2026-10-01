# v0.18 — Catálogo y oficina histórica

30 de septiembre de 2026. Continuación basada en la revisión del vídeo disponible. Los otros dos archivos son miniaturas JPEG; sus vídeos originales siguen pendientes y no bloquean el trabajo.

Implementado: catálogo persistente de cuatro estrategias del laboratorio. Cada versión queda identificada por reglas, parámetros, métricas, dataset y huella del motor. La importación repetida no duplica fichas; evidencia nueva crea una versión nueva. Evaluación de evidencia existente, historial de motivos, revisión manual, pausa, reanudación y retirada. Concurrencia mediante revisión esperada y peticiones idempotentes. No genera nuevas estrategias ni recalcula experimentos.

Filtro exploratorio v1: en las dos evaluaciones (costes base y altos), al menos 20 cierres, retorno positivo, drawdown al cierre máximo 10% y ausencia de bloqueo de riesgo. No constituye validación de rentabilidad. Aprobación manual solo para seguimiento PAPER; no conecta estas cuatro reglas con el ejecutor del replay, que conserva su política independiente. La evidencia no es un holdout virgen: el histórico ya se usó antes.

Oficina: tres vistas diferenciadas (local, histórico PAPER, diseño). El histórico equipa salas según evidencia del catálogo/ciclo y presenta eventos guardados con selección de sala. No genera informes ficticios para ocupar los diez puestos; no cambia el estado local al seleccionar un evento. Los movimientos siguen siendo ilustrativos; no hay nueva animación coreografiada por operación. Un evento histórico no se presenta como ejecución actual. Experiencia muestra resultados, sin aprendizaje automático.

Validación: 106 tests en tests/ (94 heredados, 12 nuevos) y 30 core_v09, total 136. Nuevos: importación/reinicio, versiones, aprobación condicionada, retirada, idempotencia, conflicto de revisión/petición, concurrencia, rechazo atómico de datos inválidos, aprobación/pausa/reanudación, aislamiento visual y rutas protegidas sin alterar ciclo. Navegador Edge: cuatro fichas, evaluación, persistencia al recargar, eventos, cambio de contexto, móvil sin desbordamiento y sin errores JS. Capturas revisadas. Pruebas en bases temporales.

n8n 2.41.3 sigue en la carpeta hermana n8n-local, con cuenta configurada y flujo probado para v0.17:8780. No se instala de nuevo ni se incluyen claves/base privada en este ZIP. v0.18 usa 8781. Lanzador ABRIR_MRFRESH_V018.bat. Entregas anteriores conservadas y SQLite copiado mediante respaldo consistente.

Pendientes: cola de experimentos, generador acotado, robustez ampliada/Monte Carlo, conectar estrategia aprobada con ejecución bajo política explícita, animación de transiciones, datos actuales/multiactivo y conectores. No operaciones reales. El ZIP se verifica por CRC, SHA256 y restauración de bases.
