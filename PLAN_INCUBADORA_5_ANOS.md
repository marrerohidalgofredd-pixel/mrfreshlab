# Incubadora de estrategias: cinco años

2026-10-04 · v0.40 desarrollo · Lista de aceptación canónica: PENDIENTES_PARA_OPERAR_EN_REAL.md.

Prioridad del usuario: completar estudios en BTC, oro e índices y exigir cinco años por estrategia. Preferencias de plataforma: Binance y/o FinZon; cuenta, producto, tarifas y capacidad de ejecución aún no verificados. No requiere depósitos para investigar.

| Línea | Datos conservados | Bloqueo siguiente |
|---|---|---|
| BTCUSDT spot, 1h UTC | 60 meses, septiembre 2021–agosto 2026, 43.821 velas, 60 checksums | Tres horas ausentes; integración de política causal y final ya utilizado |
| XAUUSD Dukascopy | Septiembre–noviembre 2022, 1.487 filas por cara | Siete ausencias sin explicar; calendario, costes y ampliar datos |
| USATECH Dukascopy CFD | Septiembre 2022, 500 BID + 500 ASK | 220 horas sin clasificar entre cierres/huecos; calendario y ampliar datos |
| USA500 Dukascopy CFD | Septiembre 2022, 500 BID + 500 ASK | 220 horas sin clasificar entre cierres/huecos; calendario y ampliar datos |

## Orden de trabajo

1. Datos originales y auditoría reproducible; registrar cada adquisición sin duplicar archivos ya verificados.
2. Verificar calendario, unidades y modelo de costes por instrumento. Resolver huecos sin inventar velas. Ampliar oro/índices hasta 60 meses; una muestra mensual no completa el estudio.
3. Entrada conectada al libro Campaigns mediante incubator_registry.py, con cuatro inventarios persistentes y revisiones comprobadas. Pendiente crear campañas ejecutables a partir de evidencia validada; sin endpoint ni aprobación automática.
4. Ejecutar desarrollo causal: 36 meses mínimos, ocho trimestres progresivos, máximo 12 configuraciones. Separar 12 meses de validación y 12 finales; conservar historial de uso de los datos.
5. Implementar y comprobar todos los filtros de PROTOCOLO_EVALUACION_v2.md: costes adversos, estabilidad anual/trimestral, concentración, exposición, muestra, vecinos y referencia.
6. Revisión, PAPER actual durante al menos 90 días y 30 cierres, expediente y autorización concreta antes de considerar real. Rentabilidad histórica no garantiza beneficios futuros.

Los informes y campañas antiguas no se reescriben ni aprueban con el protocolo nuevo. El diagnóstico legado de huecos conserva 48 meses y no califica como evaluación a cinco años.

Siguiente acción: contrastar sesiones/festivos históricos de las tres series Dukascopy, ampliar muestras con originales trazables y conectar el inventario a la cola de campañas. La integración de posiciones/riesgo PAPER continúa pendiente y no se marca completada.

Servicio8809 mantiene el proceso anterior; este bloque todavía no está cargado allí. No hace falta reiniciar Codex. No nueva entrega ZIP, fusión de Claude ni despliegue.

Prioridad principal confirmada por el usuario2026-10-04. Evidencia del registro: desarrollo-codex/estudios/INCUBADORA_REGISTRO_20261004.md.

Avance2026-10-04: diagnóstico BTC60meses integrado, cuatro pruebas de desarrollo guardadas (3incompletas,1negativa). Ver desarrollo-codex/estudios/INCUBADORA_HUECOS_20261004.md. Huecos y calidad aún no resueltos; validación/final cerrados.
