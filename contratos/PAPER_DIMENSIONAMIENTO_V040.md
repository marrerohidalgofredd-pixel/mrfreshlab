# Dimensionamiento BTC: contrato de escenarios v0.40

Estado 2026-10-03: módulo puro `producto/paper_sizing.py`, función `size(data, now)`; no endpoint, órdenes, red ni escritura. No sustituye al simulador previo. Modelo `btc-spot-eur-costs-1`. Alcance: compra spot BTCUSDT sin apalancamiento; no cortos, oro o índices.

## Entradas obligatorias

`now` y `as_of_ms`: enteros Unix UTC en milisegundos, no negativos. Cada bloque market/costs/fx requiere `source_ref` no vacío y fecha no futura. Antigüedad máxima market/fx 90 segundos, costs 24 horas. Una referencia aportada no acredita una fuente verificada.

| Bloque | Campos y unidades |
|---|---|
| market | instrument exactamente BINANCE:SPOT:BTCUSDT:1m:UTC; entry/stop/tick en USDT por BTC; min_qty/max_qty/qty_step en BTC; min_notional/max_notional en USDT. Límites explícitos aplicables al escenario de ambas piernas; no transformar automáticamente filtros del proveedor. |
| costs | entry_fee/exit_fee, half_spread y slippage como fracciones (0.001 = 0.1%); entry_fixed_eur/exit_fixed_eur en EUR. Cada coste debe estar presente, incluido cero explícito. |
| fx | unit EUR_PER_USDT; debit y credit EUR por USDT para compra y liquidación, con 0 < credit <= debit. No invertir unidades ni sustituir USDT por USD. |
| account | cash_eur disponible, reserved_loss_eur de posiciones existentes, risk_request_eur e historial equity_history_eur (1–1000 puntos, empieza en 50 EUR). Equity neta de liquidación; reserva es pérdida adicional desde la equity actual hasta los stops existentes. |

Números finitos no negativos; se recomiendan cadenas decimales. Booleanos rechazados. El historial y reservas son suministrados: aún no existe aquí un libro persistente que impida omitir pérdidas anteriores.

## Cálculo y salida

El riesgo permitido es el menor entre petición, 1% de min(50, equity actual) y 5 EUR menos pérdida desde capital inicial y riesgo reservado. Si cualquier punto del historial llega a 45 EUR o menos, el escenario queda bloqueado aunque después se recupere. Las ganancias no elevan el límite por operación por encima de 0.50 EUR.

Entrada ajustada adversamente por medio spread y deslizamiento, redondeada hacia arriba al tick; stop ajustado adversamente y redondeado hacia abajo. Costes de entrada/salida y conversión de cada pierna se incluyen en la pérdida. La cantidad se redondea hacia abajo y se limita por efectivo, riesgo, cantidad máxima e importe máximo. Si no alcanza los mínimos de ambas piernas se bloquea; nunca aumentar tamaño para alcanzar mínimos.

`decision` es BLOCKED o FITS_EXPLICIT_SCENARIO. En ambos casos `execution_eligible=false`, `live_orders_enabled=false`, `assumptions_verified=false`. Un resultado favorable incluye cantidad BTC, precios ajustados USDT, débito y crédito netos EUR, pérdida modelada, límites de riesgo y referencias suministradas. BLOCKED devuelve cantidad cero y motivo.

El stop modelado no garantiza pérdidas máximas ante gaps o fallos. No se deduce viabilidad ni rentabilidad de este cálculo.

## Aceptación y siguiente integración

12 pruebas focalizadas: conciliación de efectivo/pérdida, costes faltantes, FX inválido, caducidad/futuro/epoch negativo, límite acumulado, reservas, mínimos y máximos, números inválidos, estrés de costes, no mutación, menor equity y ganancias sin elevar el cap.

Integración técnica disponible: `paper_reservations.size_and_reserve` reemplaza el presupuesto suministrado por el libro persistente y calcula/reserva atómicamente; conserva pérdidas realizadas y bloqueo al suelo. Véase PAPER_RESERVAS_V040.md. `size` por sí sola sigue siendo una función de escenarios sin persistencia.

Pendiente: fuentes verificadas de comisiones/FX/reglas aplicables, valoración de posiciones abiertas, conciliación, autorización de estrategia y conexión al ejecutor PAPER del servicio. Los bloqueos COST_MODEL, EUR_QUOTE_CONVERSION, OPERATING_RULES y PAPER_RISK_GATE del diagnóstico siguen activos. Claude no debe mostrar este escenario como permiso de operación ni crear un consumidor antes de acordar endpoint.
