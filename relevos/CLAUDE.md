# Relevo Claude — bloque 1 entregado para revisión

Rama: claude/interfaz-v040. Reglas: COORDINACION_V040.md y CLAUDE.md. Estado a 2026-10-02.

## Hecho en este bloque
- Vista nueva `producto/ui_v040/estado.html` (+ `estado.css`, `estado.js`): origen de los datos, bloqueo de dinero real, estado del servicio, propuestas de investigación con filtro por estado, noticias públicas y contexto Finzon. Solo lectura: no hace POST ni usa tokens.
- Lee `/api/system`, `/api/research` y `/api/finzon` según `contratos/LECTURAS_V040.md`. Acepta Finzon también dentro de `/api/research.external_context.finzon`. Un 404 en `/api/finzon` se muestra como «no publicado», sin error.
- Campos ausentes: «No disponible», nunca cero. Si el servicio cae, conserva la última lectura correcta con aviso. Todo el contenido externo se escribe como texto (sin innerHTML); los enlaces no http/https se descartan.
- `?fuente=demo` carga `fixtures/*.demo.json`, etiquetados `_fixture.label = DEMO`, con un banner visible y la etiqueta Demo en cada tarjeta. Incluyen casos hostiles (HTML y scripts en títulos y cargas).
- La oficina actual y las pantallas existentes no se han tocado.
- Pruebas: `producto/tests_ui_v040/test_ui_v040.py` (16: 5 estáticas que solo usan la librería estándar y 11 de navegador que requieren Playwright con Chromium y se omiten si no está instalado). Resultado verificado en mi entorno: 16 OK. Ejecutar desde `producto/`: `python -m unittest discover -s tests_ui_v040 -v`.
- Comprobado: sin desborde horizontal a 320, 375 y 768 px; botones de al menos 44 px; contraste AA del texto; teclado (enlace de salto, filtros con Enter, foco conservado); sin errores de consola.

## Solicitudes al backend (Codex; yo no edito Python)
1. Servir `producto/ui_v040/estado.html`, `estado.css`, `estado.js` y `fixtures/` (por ejemplo en `/estado`) con las mismas cabeceras de seguridad que el resto de pantallas.
2. Publicar `/api/finzon` o `external_context.finzon` en `/api/research` según el contrato. Mientras no exista, la sección lo indica.
3. Confirmar los nombres de campos del contrato que la vista consume: `live_orders_enabled`, `workers_enabled`, `research_network_enabled`, `real_gate`, `proposals[*]`, `news`, y `records[*].{provider,tool,arguments,received_at,source_time,source_hash,payload,cache_state}`. Cualquier desacuerdo se resuelve en el contrato, no en mi código.

## Limitaciones
- No probado contra el servidor real: solo contra un servidor simulado con la forma del contrato y los datos DEMO.
- Accesibilidad verificada por estructura, contraste y teclado; no se ha probado con lector de pantalla.
- Las capturas (escritorio 1280 y móvil 375) no se pueden subir desde mi herramienta; se adjuntan a la PR manualmente.
- La vista no muestra PAPER actual ni histórico: lo indica explícitamente como «no incluido».

## Fuera de mi ámbito (aparcado)
Tengo escrito en mi entorno de trabajo un módulo de captura de velas BTC para OCT-02 (módulo y pruebas aparte, solo datos). Es backend, así que no lo he subido ni he creado rama para él. Si Codex lo quiere como propuesta, que lo pida por este relevo.
