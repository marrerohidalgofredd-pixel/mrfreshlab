# MRFRESHlab — Mrfresh Trading Floor

Oficina visual de diez departamentos para investigacion, Council, riesgo, memoria y
ejecucion PAPER. Todo el desarrollo y las pruebas ocurren en modo `PAPER_ONLY`.

## Estructura

```
producto/     Codigo y documentacion de Mrfresh_Trading_Floor_v0.30
estudios/     Estudios de mercado (pilotos de oro, protocolos de evaluacion)
herramientas/ Scripts de build, verificacion y archivado de versiones
```

## Documentacion clave

| Fichero | Contenido |
|---|---|
| `PLAN_OCTUBRE_2026.md` | Plan de trabajo hasta fin de octubre de 2026 |
| `ESTADO_OCTUBRE_2026.json` | Estado verificable del proyecto |
| `PENDIENTES_PARA_OPERAR_EN_REAL.md` | Lista maestra de pendientes con evidencia por ID |
| `CONTEXTO_MRFRESHLAB.md` | Contexto completo del proyecto |
| `AGENTS.md` | Instrucciones de continuidad |
| `RELEVO_OPENCODE.md` | Estado del relevo |

Dentro de `producto/` la documentacion por version sigue el patrón
`LEEME_PRIMERO_v0.NN.md` y `producto/CONTINUIDAD/` conserva el historial.

## Modo PAPER_ONLY

El producto es una herramienta de investigacion y simulacion. Desarrollar software no
autoriza ordenes reales, apertura de cuentas ni compras. El presupuesto declarado es de
50 EUR con perdida maxima total de 5 EUR y riesgo por operacion de hasta 1% con costes.

Lo que no se ha verificado sigue declarado como pendiente. No se afirma independencia
estadistica, aprobacion de estrategias ni rentabilidad.

## Ejecutar

```
cd producto
python server_v030.py
```

Servidor solo en loopback. Las operaciones de escritura exigen token temporal y origen
local. La interfaz esta en el puerto indicado por `LEEME_PRIMERO_v0.30.md`.

Pruebas: `python -m unittest discover -s tests` y el nucleo en `core_v09/`.

## Exclusiones de versionado

Este repositorio no contiene credenciales, la base de datos de n8n, material de video,
`node_modules`, artefactos de compilacion, logs ni respaldos binarios. Esos elementos se
conservan en el arbol local de trabajo y los respaldos se archivan aparte mediante
`herramientas/guardar_versiones_escritorio.py`.

Las bases SQLite de `producto/data/` si se versionan: hacen falta para reproducir las
pruebas documentadas.
## Desarrollo conjunto hacia v0.40

Leer [COORDINACION_V040.md](COORDINACION_V040.md) antes de editar. Codex: `codex/datos-v040` (datos/backend); Claude: `claude/interfaz-v040` (interfaz en `producto/ui_v040/`). Checkouts separados y PR con revisión cruzada. Instrucciones para Claude en [CLAUDE.md](CLAUDE.md). Solo se conservan descargables v0.11, v0.20 y v0.30; siguiente hito v0.40. Avances intermedios mediante commits, sin ZIP. Los ZIP de datos históricos originales son fuentes y se conservan.
