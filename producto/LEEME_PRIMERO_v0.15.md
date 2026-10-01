# MRFRESH v0.15 — Execution & Accounts

## Abrir en Windows

1. Extrae el ZIP completo en una carpeta nueva. Conserva tus versiones anteriores.
2. Ejecuta **ABRIR_MRFRESH_V015.bat** con Python 3.10 o superior instalado.
3. El lanzador hace un respaldo verificado, pasa las pruebas, regenera el laboratorio v0.14 y abre http://127.0.0.1:8765. Mantén la consola abierta.
4. Si ya hay otra versión en ese puerto, ciérrala o usa `python -X utf8 server_v015.py --port 8766 --open` después de realizar el respaldo con `python -X utf8 respaldo.py`.

## Qué puedes probar

En **Cuentas y copia de operaciones**, selecciona **Demostración sintética** y pulsa **Probar ciclo líder → seguidoras**. Simula una apertura NQ y dos seguidores MNQ con tamaños distintos, y después el cierre del grupo. Los tres saldos incluyen comisiones y deslizamiento. Son cifras de ejemplo, sin mercado conectado. El historial conserva aperturas, cierres y rechazos.

La misma decisión se ejecuta una sola vez por grupo/símbolo, incluso después de reiniciar. Una segunda pulsación no añade ganancias repetidas: queda rechazada como decisión ya ejecutada. No borres la base para seguir trabajando; los nuevos análisis deberán tener una nueva identidad de decisión.

**Activar bloqueo** impide nuevas aperturas del entorno seleccionado. Los cierres siguen permitidos. Proyecto local y demo tienen bases y bloqueos separados, claramente identificados por el selector. Este bloqueo solo controla MRFRESH PAPER, no detiene servicios externos.

**Exportar preparación Tradesyncer** descarga una referencia JSON con líder, seguidoras, ratios, mapeos y pendientes. No es un archivo importable en Tradesyncer ni establece una conexión. No contiene credenciales.

El laboratorio histórico v0.14 conserva sus 16 comparaciones, gráficos y descargas JSON/CSV. Su resultado no se mezcla con las cuentas de demostración ni autoriza operaciones.

## Alcance de esta entrega

- AccountManager, PropFirmManager, ExecutionRouter/PaperExecutor y registro SQLite persistente.
- Council recalculado sobre los informes internos; exige aprobación explícita de Riesgo, quórum, dirección coincidente, límite de riesgo y stop válido.
- Las órdenes locales requieren que los informes votantes y Riesgo indiquen el mismo símbolo y fecha `as_of` con zona horaria, de hasta 300 segundos. No se aceptan aprobaciones enviadas por el navegador.
- Límites configurables: riesgo agregado hasta stops, contratos agregados, pérdida diaria realizada con reserva de riesgo abierto, drawdown respecto al máximo de saldo realizado, símbolos, cuenta habilitada, reglas completas y bloqueo declarado de noticias.
- Si una cuenta del grupo falla, no se abre ninguna en la simulación local. Los ratios fraccionarios se rechazan; no se redondean a escondidas.
- Mapeos entre contratos de una misma familia de precio; NQ→MNQ es un ejemplo. No hay traducción automática de símbolos entre brokers.
- Aperturas y cierres atómicos, idempotencia persistente, eventos auditables y exportador de respaldo.
- Binance, MT5 y Futures son adaptadores reales bloqueados, sin conexión. La ruta efectiva siempre es PAPER.

## Preparar perfiles PAPER propios

Por defecto `accounts_paper.json` está vacío: no se inventaron cuentas tuyas. `accounts_example.json` muestra tres perfiles hipotéticos y un grupo. Copia ese archivo con otro nombre y ajusta capital, límites, contratos, instrumentos, costes, ratios y mapeos. Los importes del ejemplo no representan reglas actuales de ninguna firma.

Antes de abrir otra configuración, exporta el progreso. Arranca por ejemplo:

```
python -X utf8 respaldo.py
python -X utf8 server_v015.py --accounts mis_cuentas_paper.json --ledger data/mi_escenario_paper.db --open
```

Cada base conserva la huella de su configuración. Si intentas cambiarla sobre una base existente, el arranque se detiene para evitar reiniciar o reinterpretar saldos. Conserva esa base y crea un escenario nuevo con otro nombre; la migración de cuentas existentes queda pendiente. Mantén las bases dentro de `data` para que el respaldo las incluya.

El research local v0.13 aún no produce votos validados ni aprobación explícita de Riesgo. Por tanto, configurar cuentas por sí solo **no activa operaciones**. La demo usa informes sintéticos separados para probar el circuito completo.

## Límites del modelo

El saldo es realizado: no hay cotizaciones, valoración flotante, margen ni liquidaciones de broker. Los stops reservan riesgo, pero no existe un servicio que observe precios y los ejecute automáticamente; el cierre PAPER usa precios explícitos. Un gap puede exceder la reserva. El día contable cambia a medianoche UTC y no reproduce el calendario de cada firma. No se verifican automáticamente consistencia, payouts, objetivos ni noticias. Las reglas de fondeo completas y su fuente vigente siguen pendientes.

Tradesyncer copia eventos de una cuenta líder conectada mediante su infraestructura. Esta versión prepara el modelo y ensaya el flujo localmente. Faltan un adaptador al broker, configuración externa de cuentas, conciliación de fills/rechazos, vigilancia de desconexiones y validación en simulación del proveedor. No se ha inventado una API pública de Tradesyncer. La atomicidad de nuestro simulador no es una garantía sobre un copiador externo.

## Progreso y respaldo

`EXPORTAR_PROGRESO.bat` genera un ZIP con código, cuentas PAPER, memoria, informes, fuentes y continuidad. Conserva el ZIP v0.14 terminado en `CONTINUIDAD/versiones_originales`. El borrador anterior se conserva por separado. No se modificaron tus originales del Escritorio.

Consulta `CONTINUIDAD/PRUEBAS_v015.md` y `CONTINUIDAD/TRADESYNCER_FUENTES.md`. Próximo paso acordado: revisar los vídeos que aportes y decidir qué capacidades incorporar.
