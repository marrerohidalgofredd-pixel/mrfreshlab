# Verificación y relevo v0.30

## Primera entrega OCT-01 — v0.30 — 2026-10-01
Base de desarrollo vigente: Mrfresh_Trading_Floor_v0.30. Servicio local http://127.0.0.1:8805/; identidad y rutas en /sistema. Lanzador ABRIR_MRFRESH.bat con bloqueo de instancia, reserva previa de puerto y respaldo verificado. Los alias BAT de esta copia conducen a la misma versión. No repite tests ni recalcula laboratorio en cada apertura. Trabajadores históricos y RSS deshabilitados por defecto.

241 pruebas superadas (211 tests/ +30 core_v09). Cinco nuevas prueban bloqueo/liberación, puerto ocupado sin crear bases, identidad/HTTP/cola, restauración con preservación de filas y rechazo de corrupción/destino existente/rutas inseguras. Logs pruebas_v030.log y pruebas_core_v030.log. Respaldo completo restaurado en ../verificacion_v030_20261001; hashes y SQLite verificados; servidor restaurado inicializado en puerto efímero y cerrado. Instancia final 8805 responde; intento duplicado 8806 rechazado. Oficina y /sistema inspeccionados en navegador.

Inventario: CONTINUIDAD/INVENTARIO_v030.json; 24 snapshots de bases anteriores preservados por SQLite. Orígenes v0.17:8780, v0.21:8787, v0.29:8803 conservados. Copia consistente por base, no instantánea transaccional global; no se mezclan saldos/historiales. n8n y búsqueda social siguen pendientes de reconciliación. OCT-01 EN CURSO; S-01/S-04/P-02 no se dan por completos.

Siguiente acción: comparar registros pendientes/activos entre versiones, definir qué historial se conserva como archivo y qué se importa con procedencia; probar coherencia y cambio de lectores antes de retirar servidores anteriores. Después OCT-02, captura BTC actual. Mantener oro-piloto-5 y final reservado. PAPER_ONLY; sin bróker ni órdenes reales. Tokens exactos de sesión: no disponibles; no estimarlos desde cuota.
