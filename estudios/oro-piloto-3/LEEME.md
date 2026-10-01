# Oro piloto 3 — septiembre de 2022 adquirido

2026-10-01. Primer mes del desarrollo fijado en XAU-DATA-PLAN-1. Producto publicado v0.29 conservado. Final reservado sin descargar. No se calcularon estrategias ni rentabilidad.

## Resultado

Dos CSV originales descargados por el [exportador oficial](https://widgets.dukascopy.com/en/historical-data-export), XAU/USD, 1 Hour, UTC, fechas 1–30 septiembre 2022 inclusive y selección BID/ASK por separado. Sin pago ni cuenta. Archivos originales en `raw/`; hashes en `audit.json` y manifiesto del respaldo. La suma local detecta modificaciones, no sustituye firma del proveedor.

- 502 filas BID y 502 ASK; fechas coincidentes, sin duplicados ni desorden.
- Valores finitos, OHLC coherente, volumen no negativo y ninguna componente ASK menor que BID. Esto no certifica spreads simultáneos.
- 720 horas naturales: 502 presentes y 218 ausentes por cara.
- 216 ausencias son compatibles con el horario regular de verano aplicado provisionalmente; dos quedan sin explicar por ese horario: **5 septiembre 2022, 19:00 y 20:00 UTC**.

`audit_sample.py` reproduce la revisión estructural. `calendar_report.py` reproduce la comparación horaria utilizando el auditor del piloto 2. Se conservan todas las barras; no se rellenó ni borró ninguna.

## Por qué el calendario sigue pendiente

La [página general del proveedor](https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link/) describe la pausa de verano y una excepción genérica para festivos estadounidenses. No se encontró el aviso histórico específico de septiembre 2022 en las búsquedas realizadas. Los originales sí contienen barras a las 17:00 y 18:00 UTC del día 5; trasladar literalmente la regla genérica actual de festivos al año 2022 excluiría esos datos. No se hizo.

Las dos ausencias podrían corresponder a un cierre especial, pero eso sigue siendo una hipótesis. No se clasifican como avería confirmada ni como cierre verificado. La cobertura de calendario certificada sigue vacía: las 502 barras tienen estado de calendario no verificado, no permiso de ejecución.

## Comprobaciones y continuidad

Cuatro pruebas sobre el mes verifican estructura, contabilidad de las 720 horas, conservación de la discrepancia del día 5 y bloqueo de ejecución. También se repiten las ocho pruebas del auditor de calendario del piloto 2. Total: 12 comprobaciones superadas; no son pruebas nuevas del producto v0.29.

- [x] ORO-DATOS-202209: adquisición y auditoría inicial del primer mes BID/ASK, 2026-10-01, oro-piloto-3.
- [ ] Resolver el aviso histórico del 5 de septiembre y comprobar el resto del calendario antes de simular este mes.
- [ ] Continuar adquisición de octubre 2022 de desarrollo, conservando etiquetas provisionales y revisando cualquier cambio horario.
- [ ] Ampliar desarrollo sin abrir la evaluación final ni adaptar reglas a ella.

ORO-02/D-05 completos siguen pendientes. Ficha de unidades, financiación, costes y futura cuenta continúan abiertas. Un mes descargado no equivale a un histórico suficiente ni a una estrategia aprobada.
