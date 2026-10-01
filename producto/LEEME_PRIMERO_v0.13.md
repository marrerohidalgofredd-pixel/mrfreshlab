# Mrfresh v0.13 — Núcleo recuperado y continuidad

## Abrir en Windows
1. Extrae TODO el ZIP en una carpeta nueva. Conserva las carpetas anteriores.
2. Abre **ABRIR_MRFRESH_V013.bat**. Necesitas Python 3.10 o superior instalado con «Add Python to PATH».
3. El lanzador crea un respaldo fechado en **RESPALDOS**, comprueba 69 pruebas y abre http://127.0.0.1:8765.
4. Deja abierta la consola. Para cerrar, pulsa Ctrl+C.

Si el puerto está ocupado, cierra la instancia anterior o ejecuta:

    py -3 -X utf8 server_v013.py --port 8769 --open

La orden manual anterior omite el respaldo del lanzador. Puedes hacerlo antes con `py -3 respaldo.py`.

## Lo nuevo
Se ha recuperado el núcleo de v0.9 y conectado a la oficina: selección, DCF, riesgo, resultados, cartera, técnico, dividendos, competencia, patrones y macro. Los archivos de **entradas** se comprueban al actualizar la pantalla. Cuando cambian, se recalcula el departamento afectado; si no cambian, se reutiliza el resultado durante la sesión. Al reiniciar se recalculan los resultados y se evita duplicar los eventos ya registrados.

Ahora arranca en **ANÁLISIS LOCAL**, separado de la demo. La bandeja real recuperada no contenía datos financieros: es correcto ver puestos pendientes y NO_TRADE. El programa muestra lo que falta. No hace falta inventar datos ni rellenarlos para poder abrir la oficina.

Los cálculos no se transforman automáticamente en votos: falta definir y validar esa política. No hay confianza calibrada, órdenes reales, conexión en vivo ni PnL de esta sesión. El núcleo histórico y su simulador anterior están conservados en **core_v09**, pero su cartera de cinco agentes no se mezcla con el Council de diez departamentos.

Los formatos de entrada están explicados en **entradas/LEEME.md**. Los ocho departamentos de datos estructurados usan JSON con fuente y fecha; técnico y patrones usan CSV más metadatos. Los resultados muestran fuente declarada, fecha, antigüedad y limitaciones. Una fuente declarada no equivale a verificación independiente.

Para revisar la demo anterior, con su base de memoria separada:

    py -3 -X utf8 server_v013.py --source demo --open

La copia de memoria v0.11 recibida se conserva como data/demo_memory.db y en CONTINUIDAD/respaldo_datos_v011. La memoria del análisis local se crea separadamente como data/local_memory.db. No se ha trasladado información sintética a la memoria local.

## Cómo queda protegido el progreso
- **CONTINUIDAD/ESTADO_PROYECTO.md**: punto real del proyecto, decisiones y pendientes.
- **CONTINUIDAD/PROGRESO_ACTUAL.json**: estado estructurado para la siguiente versión.
- **CONTINUIDAD/conversaciones**: textos recuperados de las conversaciones del proyecto; no implica sincronización futura automática de ChatGPT.
- **CONTINUIDAD/referencias_visuales** y **adjuntos_recuperados**: imágenes originales y capturas disponibles.
- **CONTINUIDAD/versiones_originales**: ZIP v0.1, v0.2, v0.3_PC, v0.4, v0.9, v0.11 y v0.12.
- **RESPALDOS**: copia automática fechada antes de cada arranque con el lanzador v0.13.
- **EXPORTAR_PROGRESO.bat**: crea en **dist** un ZIP completo del proyecto en su estado actual, con código, entradas, memoria, registros, contexto, imágenes y un manifiesto de integridad. No reemplaza los ZIP anteriores.

Los respaldos usan la función de copia de SQLite para incluir cambios confirmados aunque la base use WAL. Se verifica la integridad de las bases y del ZIP. Para una instantánea coherente de todos los archivos a la vez, cierra las demás instancias antes de exportar. Son respaldos locales: no suben nada a la nube. Evitan duplicar RESPALDOS/dist dentro de sí mismos y no borran copias antiguas.

### Restaurar
Cierra la aplicación, elige un ZIP fechado de RESPALDOS o dist, extráelo **en otra carpeta** y abre el lanzador de esa copia. No sobrescribas la carpeta actual. La estructura contiene datos y código juntos. Si solo necesitas inspeccionar una versión antigua, extrae su ZIP desde CONTINUIDAD/versiones_originales en una carpeta independiente.

## Pruebas
69 pruebas superadas: 39 de Council, memoria, servidor, integración y respaldo; 30 del núcleo anterior. Incluyen restauración de SQLite con WAL, repetición de respaldo de un proyecto restaurado, fallo de respaldo sin sustituir la copia buena, ausencia de datos, entrada inválida, fecha futura, caché, persistencia y modos separados.

Se ha verificado en Edge la actualización desde archivo local, diez agentes, resultados desplegables que permanecen abiertos, selección, errores de entrada y vista móvil sin desbordamiento. No se han descargado nuevos precios ni ejecutado pruebas de rentabilidad nuevas.

Las instrucciones v0.11/v0.12 incluidas son históricas. Para esta entrega usa este LEEME.

Los resultados válidos de cada análisis se conservan por huella en data/research/results. Si después llega un archivo inválido, el resultado anterior sigue archivado pero no se muestra como vigente. Se incluyen en todos los respaldos.
