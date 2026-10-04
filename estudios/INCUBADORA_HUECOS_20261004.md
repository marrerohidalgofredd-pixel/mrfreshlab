# BTC: diagnóstico causal de interrupciones sobre cobertura de60 meses

2026-10-04 · v0.40 desarrollo · Política GAP_DIAGNOSTIC_V2_60M.

Se verificaron de nuevo los60 ZIP y CHECKSUM originales y se reconstruyeron sus43.821 velas, idénticas al archivo normalizado. Hay tres horas ausentes y dos cierres anticipados:2021-12-24 04:00 UTC y2023-03-24 12:00 UTC (horas de apertura). La importación anterior no llevaba los cierres anticipados en su resumen; ahora se extraen de las fuentes y se incorporan a la política sin modificar originales.

La política nueva exige60 meses de cobertura y separa36 de desarrollo,12 de validación y12 finales bloqueados. Los índices se calculan con fechas reales; no desplaza las ventanas por horas ausentes. Conserva la política legada de48 meses para nuevos diagnósticos heredados. El cambio de código hace que campañas anteriores sean de solo lectura conforme al control existente de versiones.

Corrección del simulador: una vela parcial no puede inventar una liquidación al final de la ventana ni omitirse silenciosamente cuando habría una entrada. Si la posición o intención queda incierta, resultado INCOMPLETE con rentabilidad null. Si no hay exposición ni entrada prevista, mantiene efectivo y reinicia calentamiento con101 velas completas. No rellena precios ni declara resuelto el hueco.

Se ejecutaron cuatro diagnósticos sobre la ventana de desarrollo2021-09–2024-08. Esto NO es una evaluación rentable de cinco años ni walk-forward completo; las cuatro configuraciones estaban predefinidas, stop_atr2 y costes hipotéticos heredados.

| Plantilla | Resultado | Interpretación |
|---|---|---|
| Tendencia | INCOMPLETE | Posición incierta ante cierre anticipado; sin rentabilidad total |
| Ruptura | INCOMPLETE | Posición incierta ante cierre anticipado; sin rentabilidad total |
| Reversión | COMPLETED, -10,1033% | Diagnóstico negativo; no avanzar como candidata aceptable |
| Combinación | INCOMPLETE | Posición incierta ante cierre anticipado; sin rentabilidad total |

COMPLETED indica que terminó el cálculo, no que pasó los filtros. La simulación usa capital virtual de laboratorio y no representa el resultado de una cuenta50EUR. No se abrieron validación ni final; no se eligió finalista.

Evidencia: INCUBADORA_BTC_DIAGNOSTICO_20261004.json, cuatro intentos persistentes en campañas; revisión2 del inventario BTC con vínculo diagnóstico y bloqueos conservados en INCUBADORA_ESTADO_TRAS_DIAGNOSTICO_20261004.json. Copia SQLite consistente previa local campaigns_before_gap60_20261004.db.

Pruebas:24 focalizadas de huecos y321 completas correctas en51.219s. Log producto/pruebas_incubadora_huecos.log. Sin modificación de UI, nuevos endpoints, reinicio8809, órdenes, despliegue o ZIP.

Siguiente: estudiar las anomalías con fuentes oficiales/datos de menor temporalidad si existen, sin atribuir una causa no verificada; resolver calendarios Dukascopy y ampliar oro/índices. Mantener las variantes fallidas/incompletas registradas y el final bloqueado. Filtros de aceptación y ejecución multiactivo de incubadora todavía pendientes.
