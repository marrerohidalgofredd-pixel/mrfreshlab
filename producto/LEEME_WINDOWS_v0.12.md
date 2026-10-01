# Mrfresh Trading Floor v0.12 — Living Trading Office

## Abrir en Windows
1. Haz clic derecho sobre Mrfresh_Trading_Floor_v0.12.zip y selecciona **Extraer todo**. No ejecutes el programa dentro del ZIP.
2. Abre la carpeta extraída Mrfresh_Trading_Floor_v0.12.
3. Necesitas Python 3.10 o superior. Si no está instalado, descárgalo de https://www.python.org/downloads/windows/ y activa **Add Python to PATH** durante la instalación.
4. Haz doble clic en **ABRIR_MRFRESH_V012.bat**. El lanzador ejecuta las 28 pruebas y abre el navegador cuando el servidor ya está preparado.
5. Deja abierta la consola. La dirección es http://127.0.0.1:8765 . Usa Edge, Chrome o Firefox actualizado.
6. Para cerrar, pulsa Ctrl+C en la consola. La memoria se conserva en data/demo_memory.db.

No requiere paquetes de Python adicionales, claves API ni servicios externos. Si Windows pregunta por un archivo descargado, revisa su origen antes de ejecutarlo.

Si el puerto está ocupado, cierra la instancia anterior. Alternativamente, abre una terminal dentro de la carpeta y ejecuta:

    py -3 server_v012.py --port 8766 --open

Para ejecutar solo las pruebas:

    py -3 -m unittest discover -s tests -v

## Qué incluye
- Oficina isométrica vectorial inspirada en las dos referencias del 28 de septiembre: puestos, monitores, agentes animados, sala del Council, zonas de trabajo, plantas y salón.
- Diez agentes originales, seleccionables con ratón, teclado o desplegable. Sus estados, señales, confianza, motivos y contadores de memoria proceden de /api/state.
- Seis zonas: Market Intelligence, Signal Lab, Risk, Data & Memory, Decision Council y Management (con Execution PAPER).
- Flujo ilustrado de información y decisiones; paneles de consenso, Risk Gate, Trade Intent, recuerdos, candidatos con fuente, reuniones, vacíos e historial con detalle de evidencia.
- Zoom, centrar, pantalla completa, pausa de la vista, actualización manual y exportación del estado JSON.
- Vista adaptable a móviles y respeto a la preferencia del sistema de reducir animaciones.
- Acceso a la oficina clásica v0.11 desde la cabecera.

## Qué significan los datos
El motor y los informes del ZIP original siguen intactos. Esta distribución es una demostración sintética en PAPER_ONLY. No hay conexión de mercado, motor de cartera, posiciones o cálculo de PnL: esos campos muestran «—», no ceros inventados. No se han añadido órdenes ni conexiones a Binance/MT5.

Los movimientos de personajes y las líneas discontinuas ilustran actividad y arquitectura; no representan desplazamientos o mensajes producidos por un agente. El color, señal y texto sí reflejan el estado de los informes. La pausa detiene las animaciones y la actualización automática de esta pestaña, no modifica el motor. Actualizar realiza una lectura incluso en pausa.

El estado se consulta cada dos segundos. Si falla la API, se marca SIN CONEXIÓN / ESTADO ANTIGUO y se detienen las animaciones. La interfaz conserva la última lectura para inspección.

El Council calcula una intención, no ejecuta una operación. No hay un botón de Kill switch ficticio: las órdenes reales ya están desactivadas en el motor.

## Compatibilidad y persistencia
Los 14 archivos originales están incluidos sin cambios de contenido (ver INFORME_PRUEBAS.md). server_v012.py añade una presentación y sirve las rutas originales /api/state y /api/memory; conserva version=0.11 en el contrato del motor y añade presentation.version=0.12. demo_server.py y el lanzador original siguen disponibles.

La memoria se crea en data/demo_memory.db. Si tienes una base de datos anterior de esta misma v0.11 que quieras conservar, cierra ambos servidores y copia esa base a data/demo_memory.db dentro de esta copia antes de abrirla. Conserva siempre el original. Este ZIP no contiene la base usada durante las verificaciones.

Los informes siguen en demo_reports.json. La integración de informes reales mantiene la API MrfreshV011 documentada en README_v0.11.md. Cambiar los informes no conecta por sí mismo un mercado.

## Archivos nuevos
- oficina_v012.html, office.css, office.js: interfaz sin dependencias externas.
- server_v012.py: servidor local, acceso serializado al motor y apertura opcional del navegador.
- ABRIR_MRFRESH_V012.bat: comprobación y arranque en Windows.
- tests/test_v012_server.py: pruebas nuevas de integración HTTP.
- INFORME_PRUEBAS.md: resultados y alcance de la verificación.
