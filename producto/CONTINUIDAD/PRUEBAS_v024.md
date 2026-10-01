# v0.24 — Límite individual del 1 %

2026-09-30. El simulador de presupuesto aplica en servidor min(riesgo solicitado, 1% de min(50 EUR, equity actual), presupuesto total restante después de pérdidas/reservas). El coste y deslizamiento modelados de ambos lados están incluidos en el riesgo. Nunca redondea hacia arriba para mínimos. Ganancias no elevan el techo de 0,50 EUR; pérdidas lo reducen (47 EUR → 0,47 EUR). Esta elección conservadora para la base del porcentaje se comunica explícitamente y no autoriza aumentar riesgo en el futuro. El tope agregado permanece 5 EUR y se conserva bloqueo al tocar 45 en el historial.

La UI muestra el límite individual y si recortó la solicitud. Ejemplos de precios/costes siguen siendo ficticios. Solo compra spot simulada en EUR, sin deuda ni cuenta conectada. No se ha instalado un control real persistente: cada escenario usa el historial proporcionado. Stops/modelo no garantizan una pérdida máxima real. No implementa límites diarios/semanales ni prueba rentabilidad.

190 pruebas: 160 tests/ + 30 core. Cinco nuevas prueban solicitud excesiva, capital reducido, ganancias sin ampliación, presupuesto agregado prioritario y solicitud menor respetada. Edge comprueba solicitud de 5 EUR reducida al límite 0,50, bloqueo por pérdidas, mínimos, token, móvil y ausencia de errores JS. Versiones anteriores preservadas. ZIP verificado con CRC/SHA256 y restauración SQLite.

Puerto8793, ABRIR_MRFRESH_V024.bat. Social permanece v21:8787 y n8n v17:8780; bases de nuevas versiones se copian al crear entrega y no sincronizan cambios posteriores de otros servidores. A-02/F-02 siguen parciales: faltan condiciones reales del proveedor, límites restantes, integración y firma de fondeo. Solo se completa la subtarea de imponer el 1% en el simulador.
