# Extensión de lectura BTC — disponible en rama Codex

2026-10-03. API aditiva implementada tras petición del usuario; integración en la UI de Claude pendiente de su revisión. No modifica el contrato de sus campos existentes.

GET `/api/btc-capture`: fotografía del estado almacenado, sin consultas al proveedor ni creación de bases. También se incluye como `btc_capture` en `/api/system` y `/health`. `/sistema` ofrece resumen visible. Cada lectura recalcula caducidad; la interfaz debe volver a consultar para actualizarse.

Campos: `instrument=BINANCE:SPOT:BTCUSDT:1m:UTC`, `status`, `bars` (null si almacenamiento ilegible,0 si no existe), `last_open_time` (milisegundos UTC o null), `received_at`, `server_time`, `observed_at`, `age_ms`, `inserted` (última consulta), `error`, `retryable`, `retry_after`. Campos que no existan aún se omiten; no convertir ausencia a0. `received_at` es recepción de la última tentativa, que puede haber fallado; no es hora de la cotización. `last_open_time` identifica última vela cerrada guardada. `age_ms` mide edad del estado, no antigüedad del último precio.

- FRESH: observaciones recientes, siempre solo investigación.
- STALE: más de90s desde recepción/cierre, o reloj incoherente.
- BLOCKED: fallo de captura o almacenamiento; puede conservar barras anteriores.
- CATCHING_UP: faltan observaciones recientes mientras se recupera el cursor.
- EMPTY: ninguna captura disponible.

Constantes: `mode=OBSERVATION_ONLY`, `live_orders_enabled=false`, `execution_eligible=false`. Ningún estado autoriza entradas. `market_connected` del servicio conserva false: este lector no está conectado a ejecución. FRESH tampoco demuestra que el supervisor siga ejecutándose; los procesos pueden haber terminado con datos aún recientes.

No hay POST ni botón de inicio remoto. Respuesta200 para estados normales y bloqueados, con motivo explícito. Un fallo HTTP se debe mostrar aparte, conservando la última lectura con aviso de pérdida de conexión. No tratar contenido de error como HTML. No requiere token. Mantiene validación de Host y cabeceras del servidor.

Pruebas:20 BTC (incluidas4HTTP) y241 de todo tests/ correctas. Cambios de estado FRESH→STALE, desconexión sin perder barras, base dañada y ausencia de captura verificados por HTTP con reloj controlado. No se ha modificado ui_v040 ni el relevo de Claude.
