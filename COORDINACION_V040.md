# Acuerdo Codex / Claude — hito v0.40

Instrucción del usuario del 2026-10-02. Sustituye la política anterior de crear copia numerada y ZIP en cada avance. Último hito de referencia: v0.30. v0.31 publicada y borrador v0.32 se rescatan como trabajo intermedio de Codex, no como próximos hitos.

## Organización

- `main`: base común y reglas; durante el desarrollo no hacer commits directos de producto. Integrar mediante PR revisada. No force-push ni reescritura de historia.
- `codex/datos-v040`: datos, backend, conciliación, conectores y pruebas del motor. Responsable: Codex.
- `claude/interfaz-v040`: interfaz/experiencia, accesibilidad y pruebas visuales. Responsable: Claude.
- Objetivo: publicar **v0.40** después de integrar ambas líneas y pasar aceptación. No saltar a v0.50 sin una decisión posterior del usuario. No publicar v0.32–v0.39 ni generar carpetas por paso.
- Usar checkouts distintos. Claude debe clonar en su entorno o usar su propio worktree; nunca ejecutar checkout/reset/pull/edición sobre el directorio de Codex. No compartir procesos de servidor ni SQLite activos entre agentes.
- Cada sesión comienza con fetch, estado de la rama, AGENTS.md, este documento, contratos y relevo propio. Si aparece trabajo ajeno sin confirmar, detener la edición de esos archivos y preservarlo.

## Propiedad de archivos

| Responsable | Puede modificar | Entregable |
|---|---|---|
| Codex | `producto/*.py`, `producto/tests/` salvo pruebas de Claude, `producto/n8n/`, `herramientas/`, `relevos/CODEX.md` | Conciliación idempotente y trazable, lector único, contratos y errores verificables, pruebas sin operaciones reales |
| Claude | `producto/ui_v040/`, `producto/tests_ui_v040/`, `relevos/CLAUDE.md` | Oficina y paneles: investigaciones pendientes, origen/antigüedad de datos, estados de conexión y bloqueo real; móvil/accesibilidad; usar fixtures etiquetados |
| Compartidos: cambio acordado previamente | `contratos/`, reglas, README, lista maestra, plan/estado, versiones y publicación | Codex coordina integración, revisando y preservando propuestas de Claude |

Claude construye la interfaz nueva bajo `ui_v040/` para no tocar los HTML/JS existentes que Codex está conservando. Puede proponer un archivo compartido en su relevo, pero no editarlo hasta que ambos acuerden dueño y orden. Codex conectará las rutas nuevas del servidor tras revisar el contrato. Si se desea otro reparto, cambiar primero este documento en una PR, nunca invadir archivos del otro por iniciativa propia.

Esta es una convención de colaboración, no un permiso exclusivo impuesto por GitHub. No se han configurado reglas remotas de protección ni identidades CODEOWNERS inexistentes. Las ramas separadas no evitan conflictos si se incumple el reparto.

## Contrato y trabajo paralelo

1. Cada rama escribe solo su relevo: commit/base, archivos modificados, pruebas, limitaciones y solicitudes al otro. No marcar trabajo ajeno como terminado.
2. Leer `contratos/LECTURAS_V040.md`; diseñar contra el contrato. Los fixtures no son datos actuales y deben verse como demo.
3. No renombrar endpoints/campos de forma unilateral. Proponer extensión compatible en relevo; acordar antes de implementar consumidor y servidor.
4. No usar cherry-pick masivo ni merge automático. Integrar PR pequeña con diff revisado y pruebas, sin aplastar cambios de la otra línea.
5. PR de Claude -> revisión de Codex; PR de Codex -> revisión de Claude o del usuario. Integración conjunta requiere ambas aceptaciones; no autoaprobar el propio trabajo.
6. En el cierre: indicar si hace falta reabrir tarea/reiniciar cliente, y por qué. Guardar el relevo antes. No reiniciar por rutina ni perder trabajo pendiente.

## Hitos y espacio

Conservar como descargables únicamente **v0.11, v0.20 y v0.30**, tal como confirmó el usuario (v0.10 nunca se descargó; v0.11 lo cubre según su confirmación). En la entrega conjunta añadir v0.40; no inventar v0.10 ni renombrar v0.11 como si lo fuera. Los ZIP retirados se registran con hash/fecha; no se reintroducen por búsquedas automáticas de respaldos.

Durante este ciclo: commits frecuentes, sin ZIP ni copias por avance; snapshots SQLite deduplicados solo antes de migraciones importantes. Mantener dependencias, vídeos originales e históricos fuente. No borrar carpetas que contienen datos únicos o sirven lectores activos sin migrar y verificar primero. No reescribir Git para ahorrar espacio: requiere otra decisión expresa.

## Aceptación v0.40

- [ ] Codex: propuestas/noticias unificadas con procedencia, conflictos conservados e importación idempotente; no mezclar saldos.
- [ ] Lectores n8n y automatización social apuntan a la misma base y se ha probado su cambio antes de retirar servicios antiguos.
- [ ] Claude: interfaz responsive, accesible, sin errores; demo/histórico/contexto/PAPER actual claramente separados.
- [ ] Contratos compatibles y revisión cruzada documentada.
- [ ] Pruebas completas y recuperación de copia verificadas; sin credenciales ni datos privados en ZIP/Git.
- [ ] Lista maestra actualizada con evidencia; autorización real sigue deshabilitada.
- [ ] Una única entrega v0.40 copiada, verificada y registrada en Escritorio/mrfreshlab.

El presupuesto de50 EUR, el límite por operación hasta1% y la pérdida total5 EUR no cambian. Desarrollo, merge, conexión y simulación no autorizan órdenes reales ni depósitos.
