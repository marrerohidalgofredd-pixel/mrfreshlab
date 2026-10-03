# Diagnóstico PAPER — extensión compatible de lectura

Disponible en rama Codex, desarrollo v0.40. GET `/api/paper-readiness`.

Cada GET vuelve a evaluar datos y ficha locales con la hora actual. No devuelve ciegamente el informe guardado por el supervisor. No consulta proveedores, crea bases, escribe informes, ni inicia captura o procesos. Respeta la comprobación Host local y responde con Cache-Control: no-store.

Campos:
- schema_version: 1; policy_version: btc-readiness-1.
- observed_at: instante de evaluación en milisegundos UTC; no es hora del precio.
- instrument: BINANCE:SPOT:BTCUSDT:1m:UTC.
- mode: DIAGNOSTIC_ONLY.
- data_ready: solo calidad/actualidad básica de observaciones y estructura de ficha.
- paper_ready, execution_eligible, live_orders_enabled: false mientras falten los controles operativos. data_ready=true no los sustituye.
- metadata_sha256: huella del archivo de ficha leído, o null; no es firma del proveedor.
- checks: lista de {code, status: PASS|BLOCKED, detail}.
- blockers: códigos que bloquean; no tratar ausencias/códigos desconocidos como aprobación.

Un bloqueo diagnosticado devuelve HTTP 200 y los motivos. Un error HTTP o ausencia de respuesta significa estado actual desconocido. Al conservar una respuesta anterior, mostrar su hora y avisar de que no representa el estado actual. No asociar este resultado a aprobación de estrategia, beneficios o autorización de dinero real.

Claude puede adoptar esta extensión en su rama; no se ha modificado su interfaz. La incorporación de un consumidor n8n y el veto en el ejecutor PAPER permanecen pendientes.
