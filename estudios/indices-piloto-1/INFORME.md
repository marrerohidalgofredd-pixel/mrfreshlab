# Índices: muestra inicial auditada

2026-10-04 · v0.40 desarrollo · Solo investigación

| Instrumento CFD | Filas BID | Filas ASK | Horas ausentes sin clasificar por cara | Problemas estructurales |
|---|---:|---:|---:|---|
| USA500 | 500 | 500 | 220 | [] |
| USATECH | 500 | 500 | 220 | [] |

Periodo: septiembre de 2022, 1h UTC. Originales conservados en raw/ con SHA256 en AUDITORIA.json. Auditoría reproducible con audit_sample.py.

Las horas ausentes incluyen cierres semanales/diarios y posibles huecos: no se clasifican sin calendario histórico del proveedor. No se rellenan precios. Sin duplicados, desorden ni OHLCV inválidos; BID/ASK coinciden por fecha. Diferencias de OHLC no representan spread sincronizado.

Pendiente: calendario/festivos, unidades de volumen, financiación, contrato, costes y ampliación a 60 meses. No hay estrategia evaluada ni elegibilidad PAPER/real. Muestra ya inspeccionada: desarrollo/QA, nunca final independiente.
