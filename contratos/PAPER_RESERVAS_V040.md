# Reservas persistentes: bloque técnico aislado

2026-10-03, desarrollo v0.40. `paper_reservations.py` todavía no es el libro completo de riesgo ni está conectado al dimensionamiento, al simulador anterior, a cuentas o a endpoints. No sustituye los libros históricos existentes.

Cada archivo representa un libro de prueba creado explícitamente con `initialize(path, book_id)`. No se sobrescribe un archivo existente. Las operaciones posteriores exigen un libro existente con versión compatible; si desaparece, fallan sin crear otro presupuesto. Nunca tratar crear otro archivo como recuperación de una cuenta.

Importes en céntimos enteros EUR, no floats. Capital fijo de prueba 5000 céntimos, reserva total de riesgo hasta 500 y por solicitud hasta 50. No hay equity variable, P&L, depósitos ni valoración de posiciones. No permite afirmar que se controla aún la pérdida acumulada durante ejecución.

`reserve(path, request_id, risk_cents, cash_cents)` comprueba y reserva riesgo y efectivo juntos mediante una transacción SQLite BEGIN IMMEDIATE. La reserva y su evento de auditoría se confirman juntos. Reintentar ID e importes idénticos no duplica; cambiar importes con el mismo ID falla. Sin margen devuelve BLOCKED sin modificar el libro.

`cancel(path, request_id)` libera únicamente una reserva previa a ejecutar; no representa cerrar una operación. La cancelación es idempotente y un ID cancelado no se reutiliza. No conectar esta función a posiciones abiertas o estados de ejecución inciertos.

`status(path)` devuelve presupuesto disponible/reservado e identidad, con mode PAPER_RESERVATION_TEST_ONLY, execution_eligible=false y live_orders_enabled=false. Errores de almacenamiento, bloqueo de base, versión o integridad se propagan: el consumidor futuro deberá mostrarlos como indisponible/bloqueado, nunca como presupuesto libre. No hay expiración automática de reservas.

Verificación: 7 pruebas focalizadas correctas en 0.429 s. Incluyen 20 solicitudes concurrentes, efectivo agotado, reapertura, reintentos, cancelación, conflicto de ID, fallo de auditoría con rollback, archivo ausente y versión incompatible. Se corrigió el cierre de conexiones de prueba en Windows; no se ejecutó nuevamente la suite completa en este bloque aislado.

Pendiente: conectar valoración y pérdidas persistentes con bloqueo irreversible al alcanzar el suelo; transición reserva/ejecución/cierre con conciliación; conversión conservadora de decimales a céntimos; fuentes de costes/FX verificadas; pruebas entre procesos y reinicio interrumpido antes de uso continuo. PAPER_RISK_GATE permanece bloqueado. Ningún cambio requerido a la UI de Claude.
