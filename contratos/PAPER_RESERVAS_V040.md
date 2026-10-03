# Reservas persistentes: bloque técnico aislado

## Actualización vigente: pérdidas e integración de dimensionamiento

2026-10-03: esquema SQLite 2. `size_and_reserve(path, request_id, scenario, now)` calcula y reserva dentro de la misma transacción. Sustituye efectivo, equity y reservas del escenario por los importes persistentes; del bloque account solo usa el riesgo solicitado. Redondea los importes consumidos hacia arriba al céntimo. Un resultado calculado favorable puede quedar bloqueado si ese redondeo supera el presupuesto. Escenario y resultado aceptados se guardan para auditoría y reintento idéntico; repetir ID no recalcula ni renueva vigencia. El resultado repetido describe una reserva previa, no una nueva autorización. Conflictos de ID fallan.

`settle_simulation(path, request_id, net_pnl_cents)` liquida una reserva con resultado **sintético neto de todos los costes**. Registra resultado, libera reserva, actualiza equity realizada y auditoría en una sola transacción. Repetir resultado idéntico no duplica pérdidas; otro resultado con el mismo ID se rechaza. Una reserva cancelada no admite liquidación y una liquidada no admite cancelación.

Equity inicial 5000 céntimos. El límite por reserva baja con equity (1%, redondeado hacia abajo al céntimo), nunca supera50 céntimos. La pérdida desde capital inicial consume el límite total500 céntimos. Alcanzar equity <=4500 activa bloqueo persistente sin función de rearme. Una pérdida superior a su reserva también bloquea aunque no alcance el suelo; se conserva la pérdida real del escenario, no se recorta al pronóstico. Reservas previas pueden liquidarse incluso bloqueado; una ganancia posterior no rearma el libro.

La integración termina en estos módulos técnicos: todavía no hay valoración de posiciones abiertas, feed de fills, adaptador al ejecutor del servicio ni endpoint/UI. No aceptar datos de cuenta o resultados externos mediante esta función sin conciliación. `execution_eligible` y `live_orders_enabled` permanecen false; PAPER_RISK_GATE sigue pendiente.

Archivos de esquema1 se rechazan sin migrarlos, borrarlos ni reiniciar presupuesto. Hasta aquí solo se han creado libros temporales de pruebas; si aparece un libro previo fuera de ellas, conservarlo y preparar una migración explícita antes de utilizarlo.

13 pruebas focalizadas correctas: las7 anteriores y6 de pérdidas/cap, bloqueo tras recuperación, liquidación idempotente, rollback de liquidación, dimensionamiento con saldo persistente y concurrencia/caducidad.


## Inicialización y errores

Cada archivo es un libro técnico de pruebas creado explícitamente con initialize(path, book_id). No se sobrescribe un archivo existente; una ruta ausente en operaciones posteriores falla sin crear presupuesto. No tratar crear otro archivo como recuperación de cuenta.

reserve permite reservas explícitas en céntimos y size_and_reserve las deriva del escenario. Las dos comparten la misma validación y transacción SQLite BEGIN IMMEDIATE. cancel libera una reserva previa a ejecución, idempotentemente; no representa cerrar una posición abierta o incierta. Un ID cancelado no se reutiliza. No hay expiración automática de reservas.

status informa equity realizada, bloqueo, efectivo/riesgo reservados y disponibles. Fallos de almacenamiento, versión incompatible o incoherencia se propagan: el futuro consumidor debe mostrarlos como indisponible/bloqueado, nunca como presupuesto libre. La prueba de concurrencia usa conexiones independientes en varios hilos; falta prueba de caída abrupta entre procesos antes de uso continuo.
