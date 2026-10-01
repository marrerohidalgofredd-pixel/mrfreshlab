# Mrfresh Trading Floor v0.9

## Coordinador de datos y puestos

Abre **`Actualizar_Oficina.bat`** para revisar la carpeta `entradas`, generar los informes posibles y abrir el tablero. La bandeja empieza sin datos financieros: los diez puestos permanecen pendientes hasta que se aporten entradas válidas. Las instrucciones de formato están en `entradas/LEEME.md`.

El coordinador registra la fuente declarada, fecha de datos y cambios de estado. Conserva `estado_departamentos.json` y `registro_coordinador.jsonl`. No recalcula entradas sin cambios dentro del mismo día. Si un archivo nuevo falla, mantiene el informe anterior en disco y marca el puesto pendiente para no presentarlo como resultado actualizado. Los informes parciales mantienen sus ampliaciones pendientes.

La vigilancia opcional se inicia con `py -3 coordinador.py --watch`. Funciona cada 30 segundos mientras está abierta esa consola. No hay ninguna vigilancia en segundo plano activada en tu PC ni búsqueda automática de fuentes. No hace falta iniciar este modo hasta que haya datos que procesar.

Para actualizar desde v0.8, conserva tu archivo de estado y los informes; copia tus futuras entradas a la carpeta nueva. El seguimiento BTC y su SQLite siguen teniendo su propia carpeta. Esta versión coordina la investigación: no modifica las reglas de trading ni activa operaciones.

## Funciones anteriores (v0.8)

## Oficina de diez departamentos

La nueva oficina está en `oficina_departamentos.html`. En Windows abre **`Abrir_Departamentos.bat`** dentro de la carpeta extraída; el navegador mostrará diez puestos, su función y los datos pendientes. Si ejecutas el panel v0.8, también hay un enlace **Abrir los diez departamentos** que lleva a `/departamentos`. La v0.3 que tengas en 8765 no se modifica y no mostrará los nuevos puestos por sí sola.

Los puestos son: selección de acciones, valoración DCF, riesgo de cartera, resultados empresariales, construcción de cartera, análisis técnico, dividendos, competencia sectorial, patrones cuantitativos e impacto macro. El primero que admite una ficha de acción sin introducir estados financieros es **`Analizar_Accion.bat`**: pide un ticker de Stooq como `AAPL.US`, intenta descargar velas diarias y genera `fichas_acciones/ficha_AAPL.US.html`. Si el proveedor no responde, desde una terminal puedes aportar un CSV propio: `py -3 analista_acciones.py AAPL.US --csv datos.csv --currency USD`. Debe contener `Date,Open,High,Low,Close,Volume`, ordenado de antiguo a reciente y al menos 260 sesiones cerradas. Para patrones se requieren 500. **No hay una acción elegida ni datos bursátiles de acciones precargados**: hasta tener ticker y velas, esos puestos siguen pendientes. La descarga pública puede cambiar o limitar el acceso; el CSV es la alternativa reproducible.

Los datos que falten quedan en `estado_departamentos.json` como **pendiente**. El programa no pone cifras de ejemplo en un informe real. Cuando dispongas de un archivo, ejecuta desde la carpeta extraída `py -3 oficina_departamentos.py --role dcf --input datos_dcf.json` (sustituye `dcf` por `screener`, `risk`, `earnings`, `portfolio`, `dividends`, `competitive` o `macro`). Para `technical` y `patterns` usa `--symbol AAPL.US` o `--input datos.csv`. Los informes comprobados van a `informes_departamentos`. Aunque se genere un informe parcial, los datos restantes continúan anotados. Conserva `estado_departamentos.json`, `informes_departamentos`, `fichas_acciones` y tus archivos de entrada al pasar a otra versión.

| Puesto | Entrada necesaria antes de calcular | Resultado disponible |
| --- | --- | --- |
| Selección | 10+ empresas con P/E, P/E sector, ingresos 5 años, deuda y payout | Ranking **dentro del universo aportado**, sin precio objetivo inventado |
| DCF | Ingresos, margen, tasas de FCFF, WACC, g, deuda, caja, acciones y cinco crecimientos | Flujos a 5 años y sensibilidad; todos los supuestos deben documentarse |
| Riesgo | Posiciones, valor, sector, región, moneda, fechas y 250 retornos diarios alineados | Pesos, correlaciones, caída histórica y escenarios aportados |
| Resultados | Cuatro trimestres reales y consenso; fecha y consenso próximo | Sorpresas y datos de próxima publicación; opciones y guía pendientes si faltan |
| Cartera | Perfil y asignación candidata al 100 % | Política provisional de pesos y revisión, sin autorizar compras |
| Técnico | 260 velas diarias cerradas, ticker y moneda | Ficha completa con condición de entrada, stop, objetivo y límites |
| Dividendos | Capital y 15–20 posiciones con pesos, yield, payout y crecimiento supuesto | Ingreso bruto y proyección ilustrativa DRIP sin fiscalidad inventada |
| Competencia | 5–7 empresas con tamaño, ingresos, margen e I+D | Comparativa; sin ganador si falta evidencia de cuota y ventaja |
| Patrones | 500 velas diarias cerradas | Resumen mensual y semanal de muestras; no declara ventaja estadística probada |
| Macro | Series con fecha, fuente, unidad y valor | Briefing de datos; ajustes de cartera pendientes sin sensibilidades |

Las firmas citadas en las capturas son inspiración de formato, **no una afiliación**. Los puestos son métodos y calculadoras reproducibles, no personas, modelos de IA entrenados ni agentes que operen cuentas. No se solicita ninguna contraseña, API key u orden real.

## Funciones anteriores (v0.7)

## Nuevo: sensibilidad a costes de ejecución

El informe **`resultados_v07/informe_v07.html`** y sus dos CSV vienen dentro del ZIP; puedes leerlos sin ejecutar nada. Para repetir la prueba en Windows, extrae el ZIP y abre **`Probar_costes.bat`** desde la carpeta extraída. Usa las velas históricas ya incluidas; no necesita Internet salvo que falten las cachés. En macOS/Linux: `python3 probar_costes.py`.

La regla original de **2 votos** se prueba en las seis ventanas independientes de 120 días de v0.5 y v0.6. Escenarios hipotéticos por lado: (1) comisión 0,10 %, deslizamiento 0 %; (2) comisión 0,10 %, deslizamiento 0,05 %; (3) comisión 0,20 %, deslizamiento 0,10 %. Se aplica peor precio tanto en compra como en venta, incluidos stops intravela. El informe muestra resultado, operaciones y caída máxima por ventana y un resumen; la media entre ventanas no es un saldo acumulado. La simulación sigue sin conocer trayectoria intravela, horquillas, liquidez, tamaños mínimos ni impuestos.

Esto **no cambia el seguimiento v0.3 en 8765**, no conecta una cuenta y no recomienda operar dinero real. El archivo `seguimiento_virtual.sqlite3` de la carpeta v0.3 debe conservarse si deseas retomar aquella sesión.

## Funciones anteriores (v0.6)

## Nuevo: selección y comprobación con datos anteriores

El informe **`resultados_v06/informe_v06.html`** ya viene dentro del ZIP. Puedes leerlo sin ejecutar nada. Si quieres recalcularlo, extrae el ZIP y abre **`Validar_reglas.bat`** desde la carpeta extraída; la caché histórica incluida evita repetir la descarga. El script guarda también `reglas_y_comprobacion.csv`. No necesita servidor ni abre una cuenta.

La prueba recorre tres tramos de 120 días de BTC/USDT entre septiembre de 2024 y agosto de 2025 UTC, anteriores a los de v0.5. Compara dos umbrales del comité (2 y 3 votos para compra o venta) en los dos primeros tramos. Selecciona según la suma de sus resultados, siempre que haya al menos diez operaciones cerradas entre ambos; en empate conserva 2 votos. **Solo después** ejecuta el tercer tramo con el umbral elegido. Cada prueba reinicia 10.000 USDT virtuales y emplea 60 velas anteriores para los indicadores.

El cambio de umbral afecta solo a la reproducción de `validar_reglas.py`. **No se aplica automáticamente al seguimiento en vivo de 8765.** El informe es evidencia histórica limitada, no una autorización para operar dinero real. Los anteriores informes de v0.5 también se incluyen en sus carpetas.

## Funciones anteriores (v0.5)

## Nuevo: comparar tres tramos automáticamente

En Windows, extrae todo el ZIP y abre **`Comparar_3_periodos.bat`** desde la carpeta extraída. La primera vez descarga 363 días de velas BTC/USDT de Binance; puede tardar varios minutos según la conexión. Las siguientes veces reutiliza el histórico descargado y validado. Al terminar abre `resultados_v05/informe_v05.html` y deja dos CSV (`comparacion_periodos.csv` y `operaciones_por_periodo.csv`) en esa misma carpeta. No hay que pulsar «Simular todo» ni mantener abierto un servidor o una pestaña de localhost. Si el navegador no abre el informe, haz doble clic sobre el HTML. La ventana negra se puede cerrar después de que aparezca **Informe y CSV guardados**.

La comparación ejecuta **tres tramos consecutivos de 120 días** entre el **4 de septiembre de 2025 y el 29 de agosto de 2026 UTC**. Usa 60 velas previas de calentamiento para cada tramo, capital virtual nuevo de 10.000 USDT y exactamente las mismas reglas en los tres. No modifica el seguimiento virtual ni su base de datos. Incluye una referencia simple que mantiene 15 % en BTC con la comisión de compra, solo para contextualizar los resultados. Cada tramo tiene capital propio y **sus resultados no se suman** como si fueran una sola cuenta.

Puedes cerrar la pestaña y detener con Ctrl+C el servidor anterior del puerto **8767** una vez exportado su CSV, y hacer lo mismo con **8766** si no usas esa reproducción. Si quieres continuar el seguimiento virtual de **8765**, deja abierta su ventana negra; su pestaña se puede cerrar y reabrir. Los archivos de resultados de v0.5 siguen disponibles al cerrar su ventana.

Para terminal de macOS/Linux: `python3 comparar_periodos.py`. La versión 0.5 añade verificación por tramos, **no ajusta parámetros ni aprende**, y no se conecta a cuentas reales. No hace falta instalar paquetes de Python.

## Funciones anteriores (v0.4)

Una oficina visual para **simular** decisiones sobre BTC/USDT. Cinco personajes explican señales y límites de riesgo. Este prototipo es un comité de reglas, **todavía no contiene modelos de IA ni aprendizaje automático**. No puede conectarse a una cuenta ni enviar órdenes reales.

## Abrirlo en tu PC

1. Descarga el ZIP, haz clic derecho en él y elige **Extraer todo**. No ejecutes archivos dentro del ZIP; la ruta correcta no contiene `.zip` ni `Temp`.
2. Instala Python 3.10 o superior desde [python.org](https://www.python.org/downloads/) si aún no lo tienes. En Windows marca **Add Python to PATH** durante la instalación.
3. En **Windows**, haz doble clic en `Backtest_180_dias.bat` para la prueba larga en el puerto **8767**. Deja abierta la ventana negra y visita **http://127.0.0.1:8767**. Pulsa **Simular todo**. Para los otros modos siguen disponibles `Iniciar_Mrfresh.bat`, `Binance_Historico.bat` y `Seguimiento_Virtual.bat`.
4. En **macOS o Linux**, abre una terminal dentro de la carpeta `mrfresh_trading_floor_v04` y ejecuta:

   `python3 app.py --source demo`

   Para el seguimiento virtual: `python3 app.py --source live`.

5. El backtest largo usa **8767**, separado de tu seguimiento virtual de v0.3 en **8765** y de la reproducción reciente en **8766**. Puedes dejar estos procesos activos a la vez. Para detener uno, pulsa **Ctrl+C en su propia ventana negra**.

## Prueba larga rápida de v0.4

`Backtest_180_dias.bat` solicita **180 días de velas horarias BTC/USDT entre el 3 de marzo y el 29 de agosto de 2026, ambos incluidos (UTC)**. La fecha final queda fija para que el resultado sea reproducible y es anterior a las 439 velas recientes que ya revisamos. Descarga los datos públicos en páginas de hasta 1000 velas; exige que no haya huecos, duplicados ni velas abiertas. Utiliza 60 velas iniciales para calcular los indicadores, de modo que simula aproximadamente 177,5 días. Puede tardar al descargar según la conexión; después, el botón **Simular todo** recorre los datos a velocidad de ordenador.

Esta prueba empieza con otros **10.000 USDT ficticios** y **no modifica** `seguimiento_virtual.sqlite3`. Queda en memoria: antes de cerrar la ventana negra, pulsa **Exportar CSV** si quieres conservar las operaciones. El panel muestra patrimonio, máximo observado, caída máxima y estadísticas de agentes. **No es aprendizaje automático ni una validación independiente de rendimiento futuro**: solo añade un periodo histórico distinto con las mismas reglas.

Desde una terminal dentro de la carpeta puedes variar el periodo, por ejemplo `py app.py --source backtest --days 90 --end-date 2026-03-01 --port 8768`. `--days` permite de 7 a 365 y `--end-date` fija el final exclusivo UTC en formato AAAA-MM-DD; también puedes usar `--end-days-ago` para una ventana relativa. Si Binance no responde o faltan velas, el programa muestra un error y no rellena huecos con precios inventados.

Para seguir una sesión virtual antigua **en v0.4**, cierra antes su ventana y copia **solo** `seguimiento_virtual.sqlite3` desde la carpeta anterior hasta la carpeta extraída de v0.4. Haz una copia de seguridad antes; no reemplaces el código nuevo por archivos antiguos. Esto solo es necesario si vas a trasladar el seguimiento virtual, no para la prueba larga en 8767. El replay histórico (`historial.sqlite3`) es independiente.

## Cambios heredados de v0.3

- El panel muestra retorno, patrimonio máximo observado, caída máxima histórica observada, operaciones cerradas, porcentaje de aciertos, factor beneficio, esperanza por operación, comisiones y rachas. Las operaciones antiguas se calculan con los importes redondeados de v0.2: puede haber diferencias de céntimos.
- Riesgo: además del límite diario del 3 %, pausa nuevas compras si el patrimonio cae al 92 % o menos del capital inicial o si se acumulan tres operaciones cerradas con pérdida en el mismo día UTC. El bloqueo por racha se libera al siguiente día UTC; la barrera de pérdida total permanece mientras el patrimonio esté bajo ella. Los stops siguen siendo virtuales y se comprueban por sondeo.
- Se guarda el régimen estimado por reglas de EMA y volatilidad. **No altera los votos ni aprende automáticamente.** Los cinco personajes visibles siguen siendo tres agentes de señales, Riesgo y Director.
- Cada señal direccional queda evaluada a 1, 3 y 5 velas cerradas posteriores, incluso si Riesgo bloqueó la operación. El panel resume aciertos a 3 velas; esos aciertos son cambios de precio y **no equivalen a ganancias operativas**. Solo se evalúan horizontes disponibles; tras una desconexión prolongada puede faltar el historial para algunas señales.
- Tras una desconexión, una señal con más de 150 segundos desde el cierre de la vela se registra como caducada y no genera compra ni venta por el comité. Los stops y el bloqueo de riesgo siguen operando al recibir un precio.

No necesitas instalar paquetes extra, abrir una cuenta ni pegar claves. **Solo si vas a iniciar el seguimiento virtual de v0.4 en 8765**, detén antes el seguimiento anterior de 8765 con Ctrl+C. La prueba larga de 8767 puede ejecutarse a la vez. Si aparece "Address already in use" o "dirección en uso", otro programa utiliza ese puerto.

## Seguimiento virtual automático

El archivo `Seguimiento_Virtual.bat` consulta velas cerradas y un precio público actual de Binance cada **30 segundos**. Al iniciar por primera vez, fija un capital virtual de **10.000 USDT** y espera la siguiente vela horaria cerrada; no compra basándose en señales de días anteriores. El comité evalúa cada vela nueva solo una vez. Al decidir comprar o vender, simula el cruce al **precio observado en el momento de la consulta**, no al precio de apertura de una vela pasada. Los stops y el límite diario se comprueban cuando llega un precio, así que **un movimiento entre sondeos, un corte de Internet o una apertura con salto pueden provocar una pérdida mayor**.

El estado se guarda en `seguimiento_virtual.sqlite3` dentro de la carpeta extraída y se recupera al iniciar otra vez desde esa **misma carpeta**. Si cierras el programa, deja de vigilar el mercado; cuando lo abras, usa la vela más reciente y omite señales perdidas durante la desconexión. El botón **Pausar compras** impide nuevas compras virtuales, aunque continúa actualizando precios, stops y posibles ventas. La caída máxima es la mayor caída *entre observaciones registradas por el programa* desde el máximo observado; no incluye movimientos ocurridos cuando estuvo cerrado.

**Si actualizas esta carpeta en el futuro, conserva `seguimiento_virtual.sqlite3`** para no perder la sesión. El histórico de la versión 0.1 permanece separado en su antiguo `historial.sqlite3` y no se importa como si fuese capital real nuevo.

## Repetir con precios históricos públicos de Binance

Cuando tengas acceso a Internet, haz doble clic en `Binance_Historico.bat` en Windows, o inicia `python3 app.py --source binance` en macOS/Linux. Lee las últimas 500 velas horarias de **BTC/USDT spot** desde el endpoint público de Binance y descarta la vela en curso. Si Binance no responde, usa `--source demo`. No es un canal de precios en tiempo real: es una reproducción de datos históricos, descargados una vez al arrancar.

El capital inicial son **10.000 USDT ficticios**, no euros. No hay conexión a Binance Testnet todavía.

## Lo que hace cada personaje

| Personaje | Regla actual |
| --- | --- |
| Técnico | RSI de 14 periodos y precio frente a EMA20. |
| Tendencia | Diferencia entre EMA20 y EMA50. |
| Volumen | Cambio de precio en cuatro horas y volumen relativo. |
| Riesgo | Máximo 15 % de exposición nominal, stop del 2 % y bloqueo por caída diaria del 3 %. |
| Director | Suma los tres votos; con al menos dos votos de compra o venta propone actuar. |

Solo compra BTC al contado o vende el BTC que la simulación ya posee; no pide préstamos ni abre cortos. Una decisión usa exclusivamente velas cerradas previas y se ejecuta en la apertura de la vela siguiente. Si el mínimo de esa vela toca el stop, la simulación sale al precio del stop; si abre por debajo, sale al precio de apertura. El movimiento dentro de una vela es desconocido, así que este resultado es una aproximación. El límite diario se evalúa al cierre; si se supera, bloquea compras y liquida en la siguiente apertura. Una apertura con salto puede exceder el límite.

Se simula una comisión del **0,10 %** al comprar y otra del **0,10 %** al vender. No se simulan horquillas, deslizamiento de órdenes normales, restricciones mínimas de tamaño ni impuestos. El rendimiento que se muestra no valida la estrategia ni predice rendimientos futuros. La serie `demo` es sintética y no sirve para evaluarla.

## Archivos

- `app.py`: servidor local, velas, análisis, riesgos, reproducción e historial.
- `live.py`: seguimiento automático, estado persistente y ejecución virtual con el precio observado.
- `history.py`: descarga y valida por páginas el periodo histórico largo.
- `Backtest_180_dias.bat`: inicia la prueba larga en Windows sin cerrar el seguimiento virtual.
- `analytics.py`: régimen estimado, horizontes de señales, puntuación descriptiva y métricas de operaciones cerradas.
- `index.html`: panel con oficina, controles, gráfico y exportación CSV.
- `test_app.py`: pruebas de límite de exposición, ejecución en la apertura siguiente, stop y salto de precio.
- `historial.sqlite3`: aparece tras arrancar; guarda decisiones y operaciones de cada sesión. «Reiniciar» empieza otra sesión sin borrar las anteriores.
- `seguimiento_virtual.sqlite3`: aparece al arrancar el modo automático; guarda la sesión que se retoma tras cerrar el programa.
- `Seguimiento_Virtual.bat`: acceso rápido en Windows al modo automático virtual.

Para ejecutar las pruebas: `py -m unittest discover -v` (Windows) o `python3 -m unittest discover -v` (macOS/Linux).

Siguiente etapa: evaluar las señales con datos separados de entrenamiento y prueba, comparar comisiones y deslizamiento con condiciones reales y después experimentar con modelos sujetos a los mismos límites. Binance Testnet y cualquier orden real son etapas distintas: **esta versión nunca envía órdenes ni solicita claves**.
