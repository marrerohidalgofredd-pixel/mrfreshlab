# Riesgo conectado al servicio: escenarios sintéticos

2026-10-03, desarrollo v0.40. Rutas aditivas en server_v031, adaptador PaperRiskService. Base independiente `data/paper_risk_scenarios.db`; no se importan saldos del ejecutor antiguo, replay histórico, demo o cuentas. No cambios en UI de Claude.

- GET `/api/paper-risk`: NOT_INITIALIZED sin crear archivo; READY_FOR_SCENARIOS o HALTED con presupuesto persistente. Error de almacenamiento devuelve503 UNAVAILABLE con ejecución falsa.
- POST `/api/paper-risk/initialize`: source local. Crea explícitamente el libro técnico de50EUR si no existe. Repetir conserva el libro y pérdidas; base dañada/incompatible falla, sin reset.
- POST `/api/paper-risk/run-scenario`: source local, request_id y scenario conforme a PAPER_DIMENSIONAMIENTO_V040.md. La hora de validación la determina el servidor; el cliente no fija now. Calcula/reserva y liquida exclusivamente el stop adverso modelado, neto de costes, redondeando pérdida hacia arriba al céntimo. No acepta P&L ni fills aportados como resultado de ejecución. Respuesta SYNTHETIC_MODELED_STOP; los escenarios sucesivos consumen presupuesto de pruebas.

POST exige Host local, token X-MRFRESH-Token de /api/execution, Origin local si está presente y cuerpo JSON <=32768 bytes. Fuente demo rechazada. No hay endpoint de rearme, cancelación o liquidación arbitraria. El libro se inicializa por petición explícita, no al arrancar o consultar.

Si falla entre reserva y liquidación, la reserva sigue reteniendo presupuesto. Reintentar **mismo ID y mismo escenario** recupera el resultado sin duplicar pérdida. Si se cambia escenario, se rechaza. Un reintento antiguo liquida un ensayo ya reservado, no ejecuta una operación con una cotización caducada. Escenarios nuevos caducados se bloquean.

El ejecutor heredado y el replay histórico mantienen sus contratos y bases. Este nuevo circuito prueba dimensionamiento→reserva→resultado sintético→pérdida persistente dentro del servicio; **no es PAPER con precios actuales**, ni demuestra rentabilidad. execution_eligible=false y live_orders_enabled=false. Los bloqueos de diagnóstico por fuentes/reglas/estrategia/conciliación permanecen. Antes de habilitar PAPER actual faltan valoración de posiciones abiertas, fuentes verificadas y adaptador de ejecución/conciliación.

Pruebas HTTP: recorrido completo/reintento/reapertura, token/fuente/caducidad, fallo inyectado entre reserva y liquidación y recuperación, base dañada sin reset. Código en tests/test_paper_risk_http.py.
