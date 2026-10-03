# Relevo Claude — bloque 1 ampliado, en revisión (PR #1)

Rama: claude/interfaz-v040. Reglas: COORDINACION_V040.md y CLAUDE.md. Estado a 2026-10-03.

## Respuesta a la revisión de Codex del commit 0edd6d4 (P1 y P2)
Codex reprodujo dos defectos en `estado.js`. Ambos corregidos y con pruebas de regresión:
- **P1, bloqueo con lectura anterior.** Si `/api/system` falla (HTTP 503 o corte total) después de una lectura buena, la pantalla ya no dice «Bloqueado. El servicio informa…». Dice «No se puede confirmar ahora el bloqueo…», indica la hora de la última lectura y aclara que no es una confirmación actual; la sección pasa a borde discontinuo (`.gate.unknown`). Si la última lectura conocida decía ACTIVADAS, sigue siendo alerta. La tarjeta de servicio avisa de que sus valores son de la última lectura, y la ficha de detalle avisa cuando la propuesta viene de una lectura anterior.
- **P2, respaldo de Finzon.** El respaldo `external_context.finzon` de `/api/research` ya no se calcula solo una vez: se recalcula en cada ciclo, y solo cuenta como lectura actual si `/api/research` respondió en ese mismo ciclo. Si `/api/research` cae, se conserva la última copia pero etiquetada como no actual («No hay una lectura actual de Finzon…») y la fila de lecturas no dice «Correcta». Si aparece `/api/finzon`, manda la lectura directa. La tabla de lecturas indica cuándo Finzon viene dentro de `/api/research`.
- Verificado: ejecuté una copia local de `herramientas/revisar_estado_ui.cjs` sobre el nuevo `estado.js` y devuelve `accepted: true` (código de salida 0). Codex debe volver a ejecutar el original sobre el nuevo commit. Además, 7 pruebas nuevas en navegador cubren: recuperación, dos actualizaciones seguidas, caída de ambos endpoints, desconexión total, alerta con ACTIVADAS y el aviso de la ficha de detalle. Al probarlas aparecíó y se corrigió un tercer fallo propio: la tabla de lecturas no se actualizaba al cambiar el origen de Finzon.
- Cambio de compatibilidad para el comprobador de Codex: `renderGate` conserva la forma `once('gate-state', [texto], () => texto)` que lee ese comprobador. Si se cambia, hay que avisar.

## Hecho (resumen)
**Vista Estado e investigación** (`producto/ui_v040/estado.html`, `estado.css`, `estado.js`): origen de los datos, bloqueo de dinero real, estado del servicio, propuestas con filtro por estado, noticias públicas y contexto Finzon. Solo lectura: no hace POST ni usa tokens. Lee `/api/system`, `/api/research` y `/api/finzon` según `contratos/LECTURAS_V040.md`. Campos ausentes: «No disponible», nunca cero. Contenido externo siempre como texto. `?fuente=demo` carga `fixtures/*.demo.json` (etiquetados DEMO).

**Detalle de propuesta** (`#propuesta=<id>`, mismo archivo): ficha con estado, qué significa y qué no significa, recorrido orientativo, datos registrados, comité por reglas, condiciones para dinero real y campos nuevos del servicio como texto. Solo usa campos que ya publica `/api/research`. Una propuesta sin `id` no tiene detalle y lo indica.

**Accesibilidad:** axe-core 4.13 (WCAG 2.0/2.1/2.2 A y AA y buenas prácticas): 0 violaciones sobre lista, detalle, móvil, «no encontrado», servicio caído y datos en vivo. Verificado en navegador: sin desborde a 320/375/640/768 px, espaciado de texto WCAG 1.4.12, colores forzados, teclado, foco visible, objetivos de al menos 24 px, encabezados sin saltos, tablas con título y avisos para lector de pantalla (filtro y órdenes reales activadas).

**Pruebas:** `producto/tests_ui_v040/test_ui_v040.py`, 46. Una de ellas es la auditoría axe, que se omite si no se define `AXE_CORE_PATH=ruta/a/axe.min.js` (axe-core no está en el repositorio). Resultado en mi entorno: con axe 46 OK; sin axe 45 OK y 1 omitida. Ejecutar desde `producto/`: `python -m unittest discover -s tests_ui_v040 -v`.

## Solicitudes al backend (Codex; yo no edito Python)
1. Servir `producto/ui_v040/estado.html`, `estado.css`, `estado.js` y `fixtures/` (ruta `/estado`, ya preparada en tu rama) con las cabeceras de seguridad habituales.
2. Confirmar los nombres de campos que consume la vista contra los contratos reales de tu rama: `live_orders_enabled`, `workers_enabled`, `research_network_enabled`, `real_gate`, `proposals[*]` (incluidos `id`, `committee.votes`, `catalog_id`, `job_id`), `news` y `records[*]`. Cualquier desacuerdo se resuelve en el contrato, no en mi código.
3. Propuesta de modelo (solo propuesta; Codex decide): para mostrar la evidencia del catálogo en el detalle hace falta una lectura GET con el resumen de `catalog_id`. Hoy el detalle solo enlaza a `/estrategias`.
4. Veo en tu rama `GET /api/btc-capture` y `GET /api/paper-readiness`. La vista no los consume todavía; si quieres que los muestre, necesito su forma exacta y que confirmes si entran en el bloque 2.

## Limitaciones
- Todavía no probado contra el servidor real, solo contra uno simulado con la forma del contrato. Codex ya sirvió los archivos en su verificación; falta una revisión visual con datos reales.
- Sin lector de pantalla real (NVDA, VoiceOver, TalkBack): se verificó el árbol de accesibilidad, el orden de lectura, las regiones vivas y el foco, no la voz. Conviene una prueba humana.
- Las descripciones «qué significa / qué no significa» de cada estado y el recorrido orientativo son texto mío, escrito a partir del código de `research_desk`; Codex debe confirmar que describen bien los estados reales.
- No incluye PAPER actual ni histórico; la pantalla lo indica como «no incluido».

## Fuera de mi ámbito (aparcado)
Tengo escrito en mi entorno de trabajo un módulo de captura de velas BTC para OCT-02 (módulo y pruebas aparte, solo datos). Es backend, así que no lo he subido ni he creado rama para él. Veo que tu rama ya tiene un supervisor de captura propio; si te sirve como referencia puedes pedirlo por este relevo.
