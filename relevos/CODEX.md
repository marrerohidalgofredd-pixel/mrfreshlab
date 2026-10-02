# Relevo Codex — preparación del ciclo v0.40

Rama: codex/datos-v040. Trabajo previo: FinZon de lectura (v0.31) y borrador de conciliación (antes denominado v0.32). Se rescata como desarrollo, sin nueva entrega numerada.

Conciliación real: 2 propuestas y31 noticias nuevas;375 observaciones de procedencia; segunda pasada cero inserciones/cero procedencia nueva. Cuatro pruebas específicas correctas. Falta prueba general y cambio de lectores. n8n requiere iniciar sesión en el navegador disponible; no se han cambiado su flujo ni la automatización social.

FinZon: caché de5 respuestas, cuota de prueba agotada, sin depósitos. Trabajo de v0.31 pasó247 pruebas. No se ha aprobado cartera real.

Siguiente: mantener un checkout propio, integrar el borrador sin ZIP, validar contratos con Claude; finalizar conciliación de lectores y probar antes de retirar servidores legados.

Recarga: no necesaria para este cambio de reglas. Catálogo directo FinZon puede requerir reabrir tarea, pero no bloquea estos trabajos.

2026-10-02: checkout propio creado en desarrollo-codex. Commit7210262 preserva código FinZon y conciliación.251 pruebas correctas. Los cambios locales en data/news_context.db, data/research_desk.db y research_events.jsonl son datos intencionales preservados; NO restaurar para limpiar git ni publicar sin revisión. Caché FinZon, snapshots y evidencias extra locales también preservados. Lectores externos siguen en servicios legacy. Limpieza de Escritorio terminada:3 hitos,23ZIP retirados,501.187.426 bytes. No afirmar limpieza completa de Documents.

## 2026-10-02 — lectores unificados en desarrollo v0.40
- [x] OCT-01-N8N-LECTOR · Flujo existente migrado a8809, identidad exacta y PAPER_ONLY exigidos, ejecución positiva y rechazo con identidad incorrecta comprobados; restauración y reexportación final verificadas. Evidencia estudios/conciliacion-20261002/LECTORES_V040.json y producto/n8n/LECTOR_V040.md. Cinco pruebas de operación superadas.
- [x] OCT-01-SOCIAL-CONFIG · Destino de automatización actualizado a8809 con comprobación de identidad y research-inbox si falla; frecuencia6h conservada. Configuración leída de vuelta; ejecución programada posterior aún pendiente. Envío duplicado de propuesta existente devuelve mismoID sin nueva fila.

Conciliación adicional:20 titulares nuevos y198 observaciones de procedencia;2 propuestas y90 titulares visibles. Servicio desarrollo-codex/producto activo en8809, instance_id=d89d601a145524a4; development=true, destino0.40, base0.31. RSS público habilitado:CoinDesk25,CNBC30,Federal Reserve20 en última consulta correcta; no son cotizaciones ni señales aprobadas. Workers de experimentación apagados y órdenes reales deshabilitadas. Sin ZIP ni entrega nueva; main y rama Claude sin cambios de producto.

OCT-01 global sigue abierto: observar próxima ejecución social, conciliar diferencias finales al retirar servicios antiguos y probar restauración integrada. Versiones antiguas siguen abiertas y pueden recibir RSS; no declarar cierre completo ni borrar sus carpetas. Siguiente: retirada controlada con inventario final de procesos y bases, manteniendo datos originales. Recarga necesaria:no; servicio de desarrollo reiniciado por Codex y flujo n8n actualizado, sin cambiar OAuth.
