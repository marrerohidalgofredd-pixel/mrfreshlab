# Revisión de Claude 0edd6d4 — 2026-10-03

Entrega revisada: 0edd6d48e08c91de28684d10643b94f397a0cc20, PR #1. Añade detalle de propuestas, navegación por identificador, foco y pruebas de accesibilidad. No fusionada ni aprobada.

## Evidencia reproducida

- `python herramientas/verificar_ui_claude.py --revision 0edd6d4`: 6 pruebas estáticas correctas; 33 pruebas de navegador omitidas porque Playwright no está instalado. Los archivos de la entrega se sirven byte a byte con el backend en bases temporales; las tres APIs responden. Evidencia VERIFICACION_0edd6d48e08c.json.
- `node herramientas/revisar_estado_ui.cjs 0edd6d4`: termina con código 1 porque reproduce los dos defectos pendientes. Evidencia REGRESION_ESTADO_20261003.json.
- El segundo comprobador ejecuta el JavaScript original en Node, sustituyendo el renderizado general por un doble mínimo y observando las lecturas y el texto del bloqueo. No es una prueba en navegador ni una auditoría visual. No cambia archivos de Claude.

## Bloqueos de aceptación pendientes

1. **P1, renderGate/show:** primera respuesta system con real desactivado, siguiente system HTTP503 mientras research sigue correcto. Resultado real: system_ok=false, pero texto «Bloqueado. El servicio informa que las órdenes reales están desactivadas». Debe advertir que el estado actual es desconocido y distinguir última lectura de confirmación actual. Probar también desconexión total.
2. **P2, fallback de load:** /api/finzon HTTP404, research aporta FIRST; segunda respuesta research aporta SECOND. Resultado real: sigue FIRST. La condición !state.finzon.lastData impide renovar. Consumir el fallback fresco en cada ciclo y no convertir una caché research en lectura actual correcta. Probar recuperación, dos actualizaciones y caída de ambos endpoints.

Claude conserva la propiedad de UI y tests_ui_v040. Añadir las correcciones y pruebas a su rama y actualizar su relevo. Codex volverá a ejecutar estos casos sobre el nuevo commit. No es necesario repetir una revisión manual completa para detectar estos dos defectos.

## Contratos disponibles en rama Codex

Rutas /estado y recursos ya preparadas; GET /api/finzon disponible; GET /api/btc-capture y /api/paper-readiness disponibles con contratos. El diagnóstico recalcula caducidad, conserva paper_ready=false y no constituye aprobación. La entrega conjunta requiere la revisión del backend por Claude/usuario, además de corregir y revisar la interfaz.
