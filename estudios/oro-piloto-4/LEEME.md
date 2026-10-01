# Oro piloto 4 — octubre de 2022

Fecha: 2026-10-01. Producto v0.29 intacto. Segundo mes de desarrollo del plan XAU-DATA-PLAN-1; ningún acceso al final reservado ni backtest nuevo.

Dos originales descargados gratuitamente desde el [exportador oficial](https://widgets.dukascopy.com/en/historical-data-export): XAU/USD, 1 Hour, UTC, BID y ASK separados, 1–31 octubre 2022 inclusive. Se conservan en `raw/`, con hashes locales en `audit.json`.

Resultado: **485 filas por cara**; fechas coincidentes, orden estricto, valores finitos, OHLC coherente, volumen no negativo, sin duplicados ni componentes ASK inferiores a BID. Las 744 horas naturales se distribuyen en 485 presentes y 259 ausentes compatibles con el horario regular provisional. Ninguna ausencia adicional respecto de esa hipótesis. No se rellenaron datos.

El 31 octubre a las 21:00 UTC no hay barra y a las 22:00 sí: se conserva la fecha UTC original, sin trasladar automáticamente el cambio horario europeo al instrumento. Esta observación no demuestra el calendario oficial de DST. Las búsquedas no localizaron un aviso histórico específico del proveedor; cobertura certificada sigue vacía. El comparador usa la hipótesis de verano del piloto3, no una regla anual certificada. Referencia general: [horarios del proveedor](https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link/).

Cuatro pruebas nuevas comprueban estructura, contabilidad horaria, últimas horas del mes y conservación del bloqueo por calendario. Se repiten las ocho del auditor de intervalos: 12 superadas. Scripts `audit_sample.py` y `calendar_report.py` generan los informes JSON; este último depende de `oro-piloto-2/calendar_audit.py`.

Acumulado adquirido de desarrollo: septiembre y octubre2022, **987 filas por cara** en archivos separados. Persisten las dos ausencias desconocidas del 5septiembre; octubre no las resuelve. La muestra QA de septiembre2026 queda fuera de este acumulado.

- [x] ORO-DATOS-202210: adquisición/auditoría inicial de octubre, 2026-10-01, oro-piloto-4.
- [ ] Próximo bloque: noviembre2022; investigar cambio estacional y cierres especiales antes de certificar el calendario.
- [ ] Resolver aviso del 5septiembre; completar unidades, costes y calendario antes de simulación.

ORO-02/D-05 abiertos. Los datos descargados no son evidencia de rentabilidad. Respaldo local incluye pilotos anteriores y lista canónica fechada.
