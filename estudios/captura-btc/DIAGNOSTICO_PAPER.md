# Motor de diagnóstico PAPER — desarrollo v0.40

Ejecutar desde producto: `python paper_readiness.py`. No necesita IA, claves, consultas de pago ni conexión a Internet. Lee observaciones.db en modo lectura y la ficha instrument.json; solo escribe data/diagnostics/paper_readiness.json. Permite --data-dir y --output para pruebas aisladas. El comando termina después de una comprobación; no deja procesos ni crea tareas programadas.

El informe separa data_ready de paper_ready y execution_eligible. Datos frescos y estructura de ficha válida no autorizan simulación ni operaciones reales. Los bloqueos pendientes están codificados: costes, conversión EUR/USDT, reglas del simulador, revisión de estrategia y límites persistentes conectados. El código no acepta campos de aprobación añadidos manualmente al JSON.

La ficha caduca tras 24 horas como política local de investigación; el feed conserva su política de 90 segundos. Cada ejecución recalcula caducidad, aunque los archivos no hayan cambiado. El validador comprueba estructura, identidad y límites, no autenticidad del proveedor ni condiciones actuales de una cuenta. La huella identifica el archivo leído; no es una firma del proveedor.

La salida incluye changed. La primera ejecución indica true; si solo transcurre tiempo y no cambia la clasificación ni la evidencia, indica false. Una caducidad o nueva ficha sí cambia la huella. Se guarda la hora de cada comprobación igualmente. Escritura atómica y exclusión entre escritores. Fallos de persistencia terminan el comando con error; un diagnóstico BLOCKED correctamente generado no es un fallo del proceso.

Integración futura con n8n o supervisor: ejecutar este comando y avisar solo cuando changed=true o falle el proceso. Aún no está conectado al programador, al ejecutor ni a la interfaz. Primero deben acordarse los puntos de integración. No sustituye pruebas de estrategia, validación operativa ni el veto en el propio ejecutor.

Prioridad solicitada por el usuario: convertir comprobaciones repetidas en motores deterministas con evidencia persistente, y reservar IA para investigación, excepciones y decisiones. No eliminar validaciones para ahorrar tokens; ejecutarlas en código.
