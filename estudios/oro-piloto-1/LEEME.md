# Oro: primera muestra de investigación

Entrega documental `oro-piloto-1`, 2026-10-01. Producto vigente: v0.29, sin cambios. Relacionado con ORO-01/02 y D-01/02/03/05.

## Decisión de investigación

Se elige provisionalmente la cotización **XAU/USD de Dukascopy** para comprobar adquisición y calidad. No es una elección de cuenta ni aprobación del instrumento para operar. BTC sigue siendo la prioridad del usuario. Los futuros MGC y el ETC siguen siendo alternativas de la comparación anterior.

El [exportador oficial](https://www.dukascopy.com/swiss/english/marketwatch/historical/) anuncia CSV gratuito. Se comprobó en el [formulario](https://widgets.dukascopy.com/en/historical-data-export) XAU/USD, 1 Hour, UTC y las dos caras por separado. Descarga realizada sin registro, credenciales ni pago. La [guía de descarga masiva](https://www.dukascopy.com/wiki/en/development/data-export/) describe AWS Requester Pays: no se utilizó. No se instaló ningún descargador externo.

## Evidencia adquirida

- Dos originales CSV en `raw/`, conservados sin modificar; selección de fechas 21–25 de septiembre de 2026 inclusive.
- 113 registros BID y 113 ASK. Mismas fechas, orden estricto, sin duplicados ni valores no finitos, OHLC coherente, volumen no negativo y ninguna componente ASK menor que BID en esta muestra.
- `audit_sample.py` reproduce la comprobación; `audit.json` conserva resultados y SHA256. Una suma local detecta cambios posteriores, no es una firma del proveedor.
- De las 120 horas naturales, faltan 7 en ambas caras: 21:00 cada día y 22:00–23:00 del viernes. No se rellenan.

El [horario general oficial](https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link/?mob=1) indica pausa de oro 21:00–22:00 GMT en verano y cierre semanal el viernes a las 21:00. Las siete ausencias son **compatibles** con esas reglas. Esta comparación documental no certifica un calendario histórico de festivos ni cambios de horario; el auditor conserva las ausencias sin clasificación automática. No extrapolar esta pauta fija al invierno.

## Límites de interpretación

No se ha calculado rentabilidad ni elegido estrategia. No hay adaptador de ejecución para oro. Los OHLC BID/ASK se agregan por separado: restar sus cierres o extremos no proporciona necesariamente un spread simultáneo negociable. Hace falta evaluar ticks sincronizados o un modelo conservador documentado para simular costes. La unidad del volumen y el tamaño/multiplicador negociable siguen pendientes. No confundir volumen del proveedor con volumen global del oro.

Estos datos fueron vistos: se etiquetan **desarrollo/control de calidad**, nunca evaluación final intacta. No conectar al motor BTC continuo: oro tiene pausas y necesita calendario, calentamiento por barras de sesión, dimensionamiento, financiación y costes propios. No ejecutar estrategias con esta muestra pequeña.

Los [términos del proveedor](https://www.dukascopy.com/swiss/english/legal-pages/terms-of-use/) son la referencia a revisar antes de redistribuir o convertir la fuente en un servicio. La descarga gratuita no equivale a licencia abierta. Los originales permanecen en respaldo local de trabajo, sin publicación web.

## Siguiente lista de trabajo

- [x] ORO-FUENTE-01: verificar fuente gratuita y obtener/auditar una muestra BID/ASK. 2026-10-01, oro-piloto-1.
- [ ] Precisar unidades de precio, volumen y ficha del instrumento; mantener desconocidos explícitos.
- [ ] Crear calendario verificado para periodos históricos, DST y festivos; distinguir pausa de dato faltante.
- [ ] Fijar fechas de desarrollo, validación y final antes de nuevas pruebas. Objetivo A-03: mínimo 48 meses; comprobar cobertura real antes de prometerla. Esta muestra no contará como final independiente.
- [ ] Descargar por bloques con manifiesto de accesos, originales y hashes; reservar final sin inspección para selección.
- [ ] Integrar lector/calendario de oro en nueva copia de producto y comprobar costes/unidades antes de probar estrategias.

ORO-01 y ORO-02 completos siguen pendientes. No abrir cuenta ni pagar datos para continuar este piloto.
