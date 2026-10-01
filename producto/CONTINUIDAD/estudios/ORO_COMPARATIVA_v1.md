# Oro — comparación inicial y decisión pendiente

Consulta: 2026-09-30. Relación con lista: ORO-01 parcial. Comparación documental terminada; falta elegir vehículo y confirmar proveedor/cuenta. No se recomienda contratar ni enviar órdenes.

## Qué cambia entre las vías

| Vía | Exposición y unidades | Datos y costes que necesitamos | Sesiones y ejecución | Consecuencia para MRFRESHlab |
|---|---|---|---|---|
| XAUUSD mediante CFD de proveedor | Contrato del proveedor sobre el precio del oro; unidades/lotes dependen de entidad y plataforma | Histórico bid/ask del proveedor, spread, financiación, comisiones y conversión si proceden | Calendario propio, pausas, reglas de órdenes y margen | Adaptador y ficha particulares; un símbolo XAUUSD genérico no basta |
| Futuros GC / Micro Gold MGC | Contratos estandarizados; GC 100 onzas troy, MGC 10; MGC cotiza en incrementos de 0,10 USD/onza, equivalentes a 1 USD por tick | Datos por vencimiento, spread, comisión total, deslizamiento, margen y roll | Mercado con calendario y vencimientos; evitar llegar a entrega según política explícita | Motor por contrato, multiplicador, vencimiento y conciliación; no ejecutar sobre una serie continua abstracta |
| Producto cotizado sobre oro físico, ejemplo iShares Physical Gold ETC | Títulos negociados en una bolsa; identificar ISIN, cotización y divisa. El ETC no debe confundirse jurídicamente con un ETF | Precios/volumen del título y bolsa, spread, comisión, cambio de divisa; gastos del producto reflejados en su valor | Sesión y calendario de la bolsa/cotización elegida | Puede estudiarse en el motor de valores una vez adaptado; no confundir precio por título con USD/onza |

Los datos de unidades y tick de MGC proceden de [CME, descripción de Micro Gold](https://www.cmegroup.com/education/lessons/micro-gold-and-micro-silver-futures-product-overview). La explicación incluye vencimiento/entrega por tratarse de futuros en el estudio; la política concreta necesita calendario y reglas del contrato/proveedor. La página de especificaciones dinámica no expuso todos sus campos en la lectura: no se inventan margen, comisiones ni último día negociable. [Ficha CME](https://www.cmegroup.com/markets/metals/precious/e-micro-gold.contractSpecs.html).

Como ejemplo de por qué el proveedor importa, OANDA UK publica XAU/USD con 100 unidades por lote estándar y horario de Nueva York de domingo a viernes 18:05–16:59. No extrapolar estos datos a otra entidad, plataforma o cuenta del usuario. Deben comprobarse festivos y horario vigente al integrar. [Horarios oficiales](https://www.oanda.com/uk-en/trading/hours-of-operation/). La financiación puede generar cargos o abonos y debe modelarse con la tasa aplicable, no una cifra universal. [Financiación oficial](https://www.oanda.com/uk-en/trading/financing-costs/). Los mínimos cambian según plataforma; quedan sin asignar hasta elegirla. [Tamaños mínimos](https://help.oanda.com/uk/en/faqs/minimum-trade-size.htm).

La documentación de [iShares Physical Gold ETC](https://www.ishares.com/uk/individual/en/products/258441/ishares-physical-gold) presenta exposición a oro físico y documentación del producto. Se incorpora como ejemplo para estudiar la vía cotizada; no se ha comprobado su disponibilidad para esta cuenta ni elegido una cotización. La forma jurídica, divisa de cotización y riesgo de cambio requieren su propia ficha. No asumir cobertura de divisa por cotizar en euros.

## Comparación práctica para el desarrollo

- XAUUSD: requiere conocer antes el proveedor. La granularidad y el coste de mantener posiciones no se pueden fijar desde el nombre del símbolo. Priorizar si el usuario ya tiene una cuenta compatible y desea estudiar ese vehículo.
- MGC: facilita una ficha de unidades estandarizada para investigar, pero añade vencimiento, roll, acceso a datos y restricciones del bróker. Su tamaño menor frente a GC no demuestra que encaje con el capital o riesgo del usuario.
- Título cotizado: permite estudiar exposición en sesiones de bolsa con una estructura diferente a derivados. No representa la misma estrategia intradía ni las mismas horas que XAUUSD/futuros. Es necesario concretar ISIN y mercado.

Estas son inferencias de ingeniería a partir de las diferencias documentadas, no una clasificación de rentabilidad. No se han comparado resultados históricos porque no hay datasets de oro validados.

## Decisión registrada

Vehículo elegido: **pendiente del usuario y de A-04**. Primer piloto general: se ha solicitado prioridad entre BTC, oro e índices/futuros. Estudiar oro no significa que deba ser el primer mercado real.

Para cerrar ORO-01: elegir familia de instrumento, registrar finalidad/temporalidad de estudio y proveedor/cotización candidato. A-01 además necesita estrategia, cuenta, plataforma y horario aprobados. No cerrar ninguno solo por esta tabla.

Siguiente trabajo independiente: mantener la ficha de instrumento con campos desconocidos explícitos y reunir catálogo de fuentes históricas autorizadas para el vehículo que se elija. No descargar un precio spot genérico y llamarlo histórico ejecutable de cualquier producto de oro.
