# Cotizaciones públicas y valoración indicativa

2026-10-03, desarrollo v0.40. public_quotes.py consulta únicamente GET público bookTicker de BTCUSDT y EURUSDT en data-api.binance.vision. No usa claves, cuentas ni órdenes. Captura manual única; sin monitor permanente ni endpoint nuevo.

Respuesta archivada con contenido original y SHA256 en estudios/captura-btc/COTIZACIONES_20261003.json. Ambos pares respondieron con bid/ask y cantidades positivas. La evidencia es una observación fechada, no una cotización permanentemente vigente. Publicar el par no acredita elegibilidad de una cuenta residente en España.

normalize exige ambos símbolos únicos, precios/cantidades positivos finitos, bid<=ask y recepción en ventana de hasta5 segundos. No existe timestamp de precio en esta respuesta: provider_quote_time=null. Se preservan inicio/recepción; no equiparar recepción a generación del precio. Si falla red, no se reutiliza caché como reciente ni se reintenta indefinidamente.

Conversión indicativa EUR por USDT: débito=1/bid EURUSDT; crédito=1/ask EURUSDT. No equiparar USDT con USD. No convertir estos valores por sí solos en comisiones o condiciones operativas verificadas.

liquidate(position, observation, costs, now) estima liquidación de una posición LONG BTCUSDT: venta al bid BTC con deslizamiento aportado y conversión comprando EUR al ask EURUSDT. Comprueba cantidad contra profundidad visible en ambas piernas. Rechaza más de5 segundos desde inicio de observación, datos futuros, unidades/instrumentos incompatibles y costes ausentes. Costes requeridos: exit_fee (fracción total de salida/conversión del escenario), slippage, exit_fixed_eur, as_of_ms y source_ref; no se presume coste cero. Compara liquidación neta contra cost_basis_eur para P&L no realizado.

Resultado INDICATIVE o BLOCKED; execution_eligible=false, live_orders_enabled=false y costs_verified=false. No contabiliza fills, no modifica reservas ni rearma riesgo. La profundidad observada no garantiza ejecución. Antes de usar en el riesgo persistente faltan procedencia y tarifas de cuenta verificadas, marcas coherentes de todas las posiciones y conciliación atómica de cambios de estado.

6 pruebas focalizadas: sentido FX/cálculo neto, libro cruzado/duplicados/valores inválidos, caducidad/reloj, costes faltantes, profundidad ambas piernas y conversión derivada manipulada. No se repitió suite completa del servicio por este módulo independiente; último resultado general293 pruebas.

Fuentes oficiales: [API REST de Binance](https://github.com/binance/binance-spot-api-docs/blob/master/rest-api.md), [comisiones de cuenta](https://github.com/binance/binance-spot-api-docs/blob/master/faqs/commission_faq.md). Las comisiones de cuenta se consultan mediante USER_DATA; las cifras de ejemplo de la documentación no son tarifas del usuario.
