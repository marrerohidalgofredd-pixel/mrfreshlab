# FinZon para MRFRESHlab — estudio inicial, 2 de octubre de 2026

**Decisión de esta entrega:** útil como fuente auxiliar de investigación; no aprobado como cartera principal ni como ejecutor. Integración implementada en v0.31, puerto 8807, pantalla `/finzon`. No se han transferido fondos ni activado agentes.

## Qué hemos comprobado realmente

La autorización OAuth funciona y Codex permite nueve herramientas concretas de lectura. El producto usa únicamente tres de ellas: búsqueda de instrumentos, observación de mercado y noticias. Se invocan por el cliente oficial de Codex, en una sesión técnica efímera, sin iniciar un turno de IA, enviar conversaciones o copiar credenciales al proyecto. Requiere Codex instalado, sesión FinZon autorizada y conexión a internet; no es un conector autónomo independiente de Codex.

Se recibieron cuatro catálogos (BTC, oro, Nasdaq y S&P 500) y una observación de BTC. El primer ensayo de conexión había consumido otra consulta. La llamada de noticias respondió `PLAN_REQUIRED`: seis consultas gratuitas utilizadas. El proveedor comunica un límite posterior de 200 consultas semanales; no verificamos ese plan ni se activó. Seis llamadas por actualización equivaldrían como máximo a 33 actualizaciones completas semanales, antes de otros usos. No sirve como alimentación continua con ese límite. Evidencia de la respuesta resumida y sin dirección privada: `FINZON_LIMITE.json`.

El software conserva lo recibido, muestra la actualización parcial y la antigüedad, y no sustituye los datos por ceros o simulaciones cuando falla el proveedor. Obtener OAuth no implica disponibilidad gratuita permanente.

## Instrumentos: coincidencias, no equivalencias

| Tema | Ejemplos devueltos por FinZon | Límite |
|---|---|---|
| BTC | BTC perpetuo, UBTC/USDC al contado | No equivale al histórico BTCUSDT spot de Binance; UBTC añade características propias del token |
| Oro | xyz:GOLD perpetuo, XAUT0/USDC | No es nuestro histórico XAU/USD ni oro físico; faltan especificaciones y derechos del token |
| Nasdaq | mkts:USTECH perpetuo; pares NASDAQ/USDC y QQQ/USDC sin liquidez declarada | El nombre no demuestra propiedad de un ETF o réplica exacta del índice |
| S&P 500 | mkts:US500 perpetuo, SPYX/USDC | Revisar colateral, emisor, horarios, oráculo y liquidación antes de cualquier estudio operativo |

El catálogo de oro estaba paginado: se guardó la primera página y se indica que hay más resultados. No se seleccionó automáticamente un instrumento. La instantánea BTC no aporta una hora global normalizada; su hora de recepción no se presenta como hora de precio. Las velas se preservan como contenido externo, sin importarlas al histórico ni al motor.

## ¿Podría servir de cartera?

Técnicamente ofrece una wallet de trading y una interfaz a Hyperliquid. FinZon afirma que no custodia fondos y permite exportar la clave; también excluye garantías sobre resultados e interrupciones. Es una descripción contractual del proveedor, no una auditoría independiente nuestra. [Términos de FinZon](https://finzon.ai/terminos).

Su página de seguridad distingue una llave para operar de la firma que permite retirar, pero afirma que las claves permanecen cifradas en el servidor. Hace falta aclarar quién puede descifrarlas, el mecanismo de exportación y cómo recuperar acceso sin FinZon. La página declara aproximadamente 0,30 USDC de coste de fondeo y 1 USDC por envío. No conocemos todavía la comisión exacta de trading aplicable a esta cuenta. [Seguridad de FinZon](https://finzon.ai/seguridad).

La guía española describe USDC por Arbitrum One y retirada mediante otro proveedor para volver a euros. Esto introduce costes de entrada/salida, riesgo de red y de paridad; no es una cuenta corriente en EUR. Sus mínimos publicados no prueban que una estrategia respete nuestro presupuesto de riesgo. [Guía del proveedor para España](https://finzon.ai/depositar/espana).

Con el presupuesto de 50 EUR, el techo de riesgo de una operación es 0,50 EUR y el tope total acordado es 5 EUR. Hay que computar conversión, comisiones, spread, deslizamiento, financiación de perpetuos y salida, sin tratar USDC como EUR. Un stop no garantiza limitar toda pérdida en presencia de saltos o liquidaciones. Por ahora no justificamos arriesgar capital para desbloquear consultas.

Las interfaces de Hyperliquid pueden añadir una comisión de constructor por ejecución; el usuario autoriza un máximo. Los máximos del protocolo no son la tarifa efectiva de FinZon. Debe verificarse la tarifa específica antes de modelar costes. [Documentación de Hyperliquid](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/builder-codes).

Para España queda pendiente determinar el servicio y el instrumento jurídicos exactos, la entidad responsable y las autorizaciones aplicables. Tener una guía de depósitos española no acredita autorización. La CNMV explica el régimen de proveedores y recomienda comprobarlos; no se ha concluido aquí que FinZon esté autorizado ni que carezca de autorización. Los derivados requieren además su clasificación propia; no se presume cobertura por MiCA. [CNMV: criptoactivos](https://www.cnmv.es/Portal/mica/regulacion-criptoactivos?lang=es), [CNMV: límites de MiCA](https://www.cnmv.es/webservices/verdocumento/ver?t=%7B5c9bd9f4-01fc-4c68-ae13-514856f0e437%7D).

## Herramientas útiles y filtro

| Capacidad | Uso para MRFRESHlab | Situación |
|---|---|---|
| Buscar mercados | Identificar símbolo, tipo y liquidez declarada | Integrado y probado con datos recibidos |
| Precio/libro/financiación | Contraste auxiliar para investigación | Observación BTC recibida; sin uso para ejecución |
| Noticias | Contexto con fecha y enlace; sin convertir titulares en señales | Conector implementado; respuesta real bloqueada por cuota |
| Velas y fundamentales | Posible fuente adicional con auditoría de cobertura/procedencia | Autorizadas en Codex; aún no importadas al motor |
| Cartera y propuestas pendientes | Conciliación futura de saldos y estado | Autorizadas en Codex; no copiadas a producto ni ZIP |
| Catálogos públicos de bots y escáner | Inspiración para hipótesis reproducibles | Fuera de la lista actual; estudiar métricas, sesgos y datos antes de habilitar |
| Agentes, órdenes, retiros, correos y alertas | Modifican estado o comprometen capital | Excluidos de la integración de lectura |

El contenido recibido, incluidas sugerencias promocionales, se trata como datos no confiables. No se siguen instrucciones del proveedor de depositar, abrir posiciones o sustituir spot por perpetuos. Ningún resultado pasa automáticamente el comité.

## Pendientes verificables

- [x] OAuth y lista explícita de herramientas de lectura.
- [x] Adaptador público aislado, caché con procedencia, pantalla y actualización manual.
- [x] Catálogos y observación BTC recibidos; bloqueo de cuota visible.
- [ ] Noticias y futuras lecturas disponibles sin bloqueo del proveedor.
- [ ] Política de cuota/coste antes de automatizar frecuencia.
- [ ] Auditoría de timestamps, instrumentos, cobertura y contraste independiente antes de alimentar estudios.
- [ ] Verificación de claves, recuperación, autorización aplicable y costes completos antes de evaluar cartera real.
- [ ] Evaluación A-03 y PAPER calificable antes de cualquier consideración de ejecución.

Se mantiene OCT-01 abierto: la conciliación de bases/lectores antiguos es un trabajo distinto y no se declara resuelta en esta entrega.
