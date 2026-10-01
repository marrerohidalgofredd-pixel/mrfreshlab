# Contrato interno v0.15

Servidor solo en loopback. GET `/api/execution` devuelve snapshots local/demo y un token temporal. POST requiere `Content-Type: application/json`, `X-MRFRESH-Token` y origen local. No se almacena el token. No hay CORS ni archivos arbitrarios expuestos.

- GET `/api/tradesyncer-plan`: referencias manuales local/demo; `connected=false`, `importable_into_tradesyncer=false`.
- POST `/api/execution/kill`: `{source:"local"|"demo", enabled:true|false, request_id:"único"}`.
- POST `/api/execution/demo`: `{source:"demo", request_id:"único"}`. Fixture sintética interna, apertura/cierre en base separada.
- POST `/api/execution/preview` o `/open`: `{source:"local", request_id:"único", order:{group,symbol,side,quantity,entry,stop}}`. El servidor obtiene informes de research local, no del cliente; actualmente no hay política de señales y las aperturas quedan bloqueadas. `preview` no escribe eventos ni posiciones; `open` persiste su resultado.
- POST `/api/execution/close`: `{source,request_id,group,prices:{NQ:20010,MNQ:20010}}`. Solo cierre PAPER a precios explícitos. Requiere todos los símbolos abiertos del grupo; fallo en uno revierte todos.
- GET `/api/state`: mantiene el estado anterior y añade `execution` local. La versión del motor sigue identificada como 0.11; `presentation.version` identifica la aplicación 0.15.

Un mismo request_id y payload devuelve el resultado anterior sin repetir efectos; mismo ID con otro payload produce error. Otra petición con la misma decisión Council/grupo/símbolo es rechazada, incluso tras cierre. Los IDs deben medir 1–128 caracteres (demo añade sufijos, usar hasta 120).

Las rutas solicitadas en perfiles son descriptivas. Todos los fills son PAPER. Fechas y reglas hipotéticas no prueban aprobación de una firma. El endpoint no crea votos ni convierte una ficha de research en una señal.
