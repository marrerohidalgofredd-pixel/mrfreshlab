# Pruebas v0.31 — 2026-10-02



## v0.31 — FinZon como contexto externo — 2026-10-02
Nueva copia desde v0.30 preservada. Servicio 8807, lanzador ABRIR_MRFRESH.bat y alias ABRIR_MRFRESH_V031.bat; pantalla /finzon enlazada desde oficina/investigación. Nueve herramientas de lectura autorizadas en Codex; el producto usa exclusivamente búsqueda de mercados, observación y noticias mediante Codex app-server. Sesión técnica efímera sin turno de IA, sin copiar tokens ni exportar datos privados de cartera. Requiere instalación y OAuth de Codex en este ordenador. GET no consulta al proveedor; actualización manual POST con token/origen, sin trabajadores de red al arrancar.

Cuatro catálogos reales y una observación BTC recibidos; caché separada data/finzon/context.json, procedencia, hash y recepción. Hora del precio no normalizada, sin sustituirla por recepción; caducidad de caché y alarma para aperturas de velas futuras. No alimenta órdenes, históricos, campañas ni comité. Fallos conservan datos antiguos identificados. Noticias no recibidas: PLAN_REQUIRED después de seis consultas gratuitas (una prueba inicial más cinco de integración). No se realizó depósito ni se amplió autorización. Informe ESTUDIO_FINZON_20261002.md: fuente auxiliar útil; cartera real no validada, pendientes costes, recuperación/claves, autorización aplicable y límite de consultas. Cuota de200/semana solo declaración del proveedor.

247 pruebas superadas:217 tests/ y30 core_v09. Seis nuevas prueban veto de herramientas fuera de lista, errores/cuota y datos inválidos, fechas futuras/no inferir hora, caché antigua y conservación ante fallo, actualización parcial y protección HTTP/origen/token. Pantalla inspeccionada en navegador. Evidencias en PRUEBAS_v031.md, pruebas_v031.log, pruebas_core_v031.log y FINZON_LIMITE.json. Preparación de ZIP por respaldo.py y restauración verificable; resultado final de archivo en registro del Escritorio.

Requisito persistente en AGENTS.md: al cerrar cada turno indicar si hace falta reabrir tarea/reiniciar Codex, guardar continuidad antes y no repetir OAuth. Estado actual: la integración del producto funciona mediante el cliente oficial sin reiniciar; catálogo directo de esta conversación aún sin FinZon, reabrir tarea si se desea cargarlo (reiniciar Codex solo si persiste).

OCT-01 sigue abierto. Base activa v0.31; siguiente: migrar con procedencia/idempotencia RSS y propuestas desde las versiones antiguas, sin sumar saldos. Automatización social de este turno registró una segunda propuesta en v0.21: drawdown móvil intradía, solo extracto de búsqueda, reviewed=false; apertura Facebook bloqueada, TikTok robots.txt, Instagram sin candidato verificable. Conservar ambas propuestas al conciliar; nueva evidencia research-inbox/revision_social_20261002_finzon_turno.json. No modificar la automatización para usar v0.31 antes de migrar.

Pruebas ejecutadas: python -m unittest discover -s tests (217); python -m unittest discover -s core_v09 (30). Sin consultas de red en tests; prueba MCP real separada con cinco respuestas guardadas.
