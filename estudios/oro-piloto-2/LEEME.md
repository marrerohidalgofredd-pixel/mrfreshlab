# Oro piloto 2 — calendario y plan de adquisición

2026-10-01. Herramienta de estudio separada; producto publicado v0.29 intacto. No hay nuevos backtests ni autorización de PAPER actual o real.

## Trabajo terminado

Se implementó un auditor de calendario basado en intervalos UTC explícitos. Distingue cierre documentado, ausencia con sesión verificada, calendario desconocido, sesión parcial y barras presentes durante un cierre. No rellena ni borra barras. Los intervalos son [inicio, fin): una pausa hasta las 22:00 no elimina la barra que empieza a las 22:00.

No se infieren festivos mirando los huecos. Un horario general no se transforma en calendario histórico certificado. Las excepciones de festivos, cambios de horario y pausas parciales deben introducirse con su fuente y periodo. La conversión de horarios estacionales a UTC aún requiere evidencia del proveedor; los tests de verano/invierno solo comprueban el manejo de intervalos explícitos, no validan fechas de DST.

`calendar_audit.py` se comprobó con **8 pruebas superadas** en `test_calendar.py`: intervalos abiertos por el extremo final, desconocidos, evidencia provisional, ausencias, cierres parciales, barras contradictorias, fechas/duplicados y horarios UTC estacionales. Aplicado a los originales del piloto 1: por cara, 113 barras presentes con calendario aún no certificado y 7 ausencias compatibles con horario regular. Evidencia reproducible en `sample_calendar_report.json`; hashes de los originales incluidos.

## Ficha de referencia

`instrument_draft.json` conserva los campos desconocidos. La [ficha oficial de oro](https://www.dukascopy.com/swiss/english/cfd/range-of-markets/gold/) describe un CFD sobre oro spot, mínimo de una onza troy y, para MT4, 100 onzas por lote y mínimo de 0,01 lotes. Se registran como referencias publicadas, no como configuración de una cuenta del usuario. Falta elegir entidad y plataforma y verificar sus condiciones.

El [horario general](https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link/) publica pausas estacionales y excepciones por festivos estadounidenses. No se han recopilado todos los avisos históricos. La unidad del volumen del CSV sigue sin confirmar: no se extrapola la especificación de otro formato o de un foro antiguo. No se implementan señales de volumen con ella.

## Fechas fijadas antes de ampliar

`data_plan.json` fija el objetivo de 48 meses, todavía sin cobertura comprobada:

| Uso | Desde incluido | Hasta excluido |
|---|---|---|
| Desarrollo | 2022-09-01 | 2024-09-01 |
| Validación | 2024-09-01 | 2025-09-01 |
| Final reservado | 2025-09-01 | 2026-09-01 |

La muestra 21–25 septiembre 2026 queda fuera: ya fue inspeccionada para control de calidad. El siguiente bloque a adquirir será de desarrollo. El final queda sin descargar por ahora. El plan conserva el hash del protocolo A-03 original; no constituye una campaña aprobada ni certifica que nadie haya utilizado antes esos datos. El bloqueo de descarga es una regla del plan, no un control de acceso del sistema operativo.

## Continuación

- [x] ORO-CAL-BASE-01: auditor conservador de intervalos, informe de muestra y ocho pruebas, oro-piloto-2.
- [ ] Recopilar avisos oficiales y calendario histórico del primer bloque de desarrollo, incluyendo festivos y DST.
- [ ] Descargar septiembre 2022 BID/ASK por el exportador gratuito y auditar originales contra dicho calendario; registrar cualquier límite de cobertura.
- [ ] Ampliar el resto de desarrollo, después validación, conservando manifiesto de accesos.
- [ ] Confirmar unidades, costes, financiación y plataforma antes del adaptador de simulación de oro.

ORO-01/02/03, D-01/D-03/D-05 permanecen abiertos. No se amplió el histórico en esta entrega: se prepararon los controles y se congelaron las fechas antes de hacerlo. Mantener junto al piloto 1; respaldo local con copia de su evidencia, sin redistribución pública de cotizaciones.
