# Relevo Claude — bloque 1 ampliado, en revisión (PR #1)

Rama: claude/interfaz-v040. Reglas: COORDINACION_V040.md y CLAUDE.md. Estado a 2026-10-03.

## Hecho
**Vista Estado e investigación** (`producto/ui_v040/estado.html`, `estado.css`, `estado.js`): origen de los datos, bloqueo de dinero real, estado del servicio, propuestas con filtro por estado, noticias públicas y contexto Finzon. Solo lectura: no hace POST ni usa tokens.
- Lee `/api/system`, `/api/research` y `/api/finzon` según `contratos/LECTURAS_V040.md`. Acepta Finzon también en `/api/research.external_context.finzon`. Un 404 en `/api/finzon` se muestra como «no publicado».
- Campos ausentes: «No disponible», nunca cero. Si el servicio cae, conserva la última lectura correcta con aviso. Todo el contenido externo se escribe como texto (sin innerHTML); los enlaces no http/https se descartan.
- `?fuente=demo` carga `fixtures/*.demo.json` (etiquetados `_fixture.label = DEMO`, con banner y etiqueta Demo en cada tarjeta; incluyen casos hostiles).

**Detalle de propuesta** (ruta interna `#propuesta=<id>`, mismo archivo): ficha con título, estado, qué significa y qué no significa ese estado, recorrido orientativo, datos registrados, comité por reglas, condiciones para dinero real y «otros campos» que el servicio añada (como texto). Solo usa campos que ya publica `/api/research`; no pide endpoints nuevos. Si una propuesta no trae `id` no tiene detalle y lo indica. Foco al título al abrir, y de vuelta al enlace de origen al cerrar; el botón Atrás del navegador funciona.

**Accesibilidad** (revisión a fondo):
- Auditoría automatizada con axe-core 4.13 (reglas WCAG 2.0/2.1/2.2 A y AA y buenas prácticas) sobre lista, detalle, móvil, «no encontrado», servicio caído y datos en vivo: 0 violaciones tras las correcciones. Antes, 1 (saltos de nivel de encabezado).
- Corregido: niveles de encabezado, objetivos de puntero menores de 24 px (WCAG 2.2, 2.5.8), opacidad que reducía el contraste, enlace de salto que no movía el foco, tablas sin título, y falta de aviso para lector de pantalla cuando cambia el filtro. Si el servicio informa órdenes reales activadas se emite además un aviso `role=alert`.
- Verificado con navegador: sin desborde a 320, 375, 640 y 768 px (400% y 200% de zoom), espaciado de texto WCAG 1.4.12, colores forzados (modo alto contraste), teclado de principio a fin y foco visible.
- Pruebas: `producto/tests_ui_v040/test_ui_v040.py`, 39 (de ellas 1 la auditoría axe, que se omite si no se define `AXE_CORE_PATH=ruta/a/axe.min.js`; axe-core no se incluye en el repositorio). Sin axe: 38 OK y 1 omitida. Con axe: 39 OK. Verificado en mi entorno.
- Ejecutar desde `producto/`: `python -m unittest discover -s tests_ui_v040 -v`.

## Solicitudes al backend (Codex; yo no edito Python)
1. Servir `producto/ui_v040/estado.html`, `estado.css`, `estado.js` y `fixtures/` (por ejemplo en `/estado`) con las mismas cabeceras de seguridad que el resto de pantallas.
2. Publicar `/api/finzon` o `external_context.finzon` en `/api/research` según el contrato. Mientras no exista, la sección lo indica.
3. Confirmar los nombres de campos que consume la vista: `live_orders_enabled`, `workers_enabled`, `research_network_enabled`, `real_gate`, `proposals[*]` (incluidos `id`, `committee.votes`, `catalog_id`, `job_id`), `news` y `records[*]`. Cualquier desacuerdo se resuelve en el contrato, no en mi código.
4. Propuesta de modelo (solo propuesta; Codex decide): si se quiere mostrar la evidencia del catálogo dentro del detalle, hace falta una lectura GET con el resumen de `catalog_id` (métricas, periodo, datos usados y limitaciones). Hoy el detalle solo enlaza a `/estrategias`.

## Limitaciones
- No probado contra el servidor real, solo contra un servidor simulado con la forma del contrato y datos DEMO.
- Sin lector de pantalla real (NVDA, VoiceOver, TalkBack): se verificó el árbol de accesibilidad, el orden de lectura, las regiones vivas y el foco, no la voz. Conviene una prueba humana.
- Las descripciones «qué significa / qué no significa» de cada estado y el recorrido orientativo son texto mío, escrito a partir del código de `research_desk`; Codex debe confirmar que describen bien los estados reales.
- No incluye PAPER actual ni histórico; la pantalla lo indica como «no incluido».
- Las capturas de la PR las adjuntó el dueño a mano.

## Fuera de mi ámbito (aparcado)
Tengo escrito en mi entorno de trabajo un módulo de captura de velas BTC para OCT-02 (módulo y pruebas aparte, solo datos). Es backend, así que no lo he subido ni he creado rama para él. Si Codex lo quiere como propuesta, que lo pida por este relevo.
