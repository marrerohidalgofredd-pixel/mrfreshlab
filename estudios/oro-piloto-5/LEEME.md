# Oro piloto 5 — noviembre de 2022

2026-10-01. Producto v0.29 conservado. Tercer mes de desarrollo, sin backtests ni acceso al final reservado.

Descarga gratuita desde el [exportador oficial](https://widgets.dukascopy.com/en/historical-data-export): XAU/USD, 1 Hour, UTC, BID/ASK por separado, 1–30 noviembre 2022. Originales en `raw/`, hashes locales en `audit.json`.

**500 filas por cara**, fechas coincidentes y sin errores estructurales detectados: orden, duplicados, valores finitos, OHLC, volumen no negativo y componentes ASK/BID. No equivale a validar un spread simultáneo. Acumulado septiembre–noviembre: **1.487 filas por cara**, archivos separados.

## Cambio horario documentado

Se leyó el [aviso del proveedor publicado el 4 noviembre 2022](https://www.dukascopy.com/swiss/sk/about/ournews/daylight-savings-time-ends-in-us-dbl202475): desde el domingo 6noviembre aplica horario de invierno y liquidación diaria a22:00GMT. El comparador cambia la hora de referencia21→22 en esa fecha. Los datos muestran pausa21UTC el3noviembre y22UTC el7noviembre, con barras presentes a continuación.

Esto verifica la fecha del cambio, no todos los cierres. La duración diaria y el horario semanal se contrastan provisionalmente con la [ficha general](https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link/). Cobertura histórica completa no certificada. El aviso de marzo2022 localizado contiene una inconsistencia de año en el texto; no se usa para certificar marzo.

De720horas naturales:500presentes,215ausentes compatibles con el horario regular estacional y5ausentes no explicadas por ese horario:24nov20/21UTC y25nov19/20/21UTC. No se rellenan ni se consideran cierres verificados por coincidir con posibles festivos. Falta aviso específico del proveedor para esas jornadas.

`audit_sample.py` y `calendar_report.py` reproducen la auditoría. El segundo depende de piloto2/calendar_audit.py. Cuatro pruebas del mes cubren estructura,720horas,cambio observado y cinco ausencias conservadas; también se ejecutan las ocho del auditor base. No son pruebas del producto v0.29.

- [x] ORO-DATOS-202211: adquisición y auditoría inicial, oro-piloto-5,2026-10-01.
- [ ] Resolver avisos24/25noviembre y5septiembre antes de simular esos periodos.
- [ ] Siguiente adquisición: diciembre2022, con revisión de cierres navideños.

ORO-02/D-05 siguen abiertos. Costes, unidades, calendario completo y adaptación del motor pendientes; ninguna estrategia aprobada.
