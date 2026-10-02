# Captura BTC de investigación

La ficha obtenida por exchangeInfo conserva los filtros públicos BTCUSDT spot: precio en USDT/BTC, volumen en BTC, velas1mUTC. Comisiones y elegibilidad de cuenta siguen desconocidas; ningún filtro público autoriza operaciones. Definiciones oficiales: https://developers.binance.com/en/docs/products/spot/filters y https://developers.binance.com/en/docs/catalog/core-trading-spot-trading/api/rest-api/general.

Desde producto ejecutar `python btc_supervisor.py --cycles 120 --interval 60`. Es una sesión acotada, sin arranque automático de Windows. Máximo1440consultas y24horas por sesión; intervalo30–300segundos. Ctrl+C detiene, y el cursor persistente permite reanudar con solapamiento. Un bloqueo de carpeta impide dos supervisores o una consulta manual simultánea. `python btc_capture.py --status` solo lee el estado, sin red.

Hasta3fallos temporales consecutivos, espera progresiva y respeto de Retry-After numérico; si exige más de1hora se detiene para revisión.403/418 y errores de integridad no se reintentan. Respuestas originales se guardan por SHA256 con URL y recepción; límite100MB requiere revisión manual, sin borrado automático. No son un respaldo ni una serie independiente aprobada: el lote inicial incluye horas anteriores al comienzo de captura.

Estado actual: sesiones de prueba terminadas; ningún capturador persistente queda ejecutándose. Sesión real de2consultas más verificación final de1consulta.16pruebas correctas. Evidencia SUPERVISOR_20261002.json. La base y respuestas permanecen locales; Git guarda código y evidencia resumida.

Pendiente: conectar estado a API/interfaz tras acordar contrato con Claude, validación de tamaño/costes para el instrumento operativo, pruebas prolongadas y propagación del veto a PAPER actual. No está conectada a ejecución, cuentas ni comité. Una captura FRESH no significa estrategia aprobada.
