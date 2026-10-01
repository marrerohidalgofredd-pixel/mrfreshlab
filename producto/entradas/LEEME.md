# Bandeja de datos

Esta carpeta queda vacía de datos financieros hasta que estén disponibles. No hay que rellenarla ahora.

Los puestos `screener`, `dcf`, `risk`, `earnings`, `portfolio`, `dividends`, `competitive` y `macro` reciben un archivo con su nombre, por ejemplo `dcf.json`. El formato es:

```json
{
  "metadatos": {
    "fuente": null,
    "fecha_datos": null
  },
  "datos": {}
}
```

Los `null` significan pendiente; no son valores financieros ni permiten generar un informe. `fecha_datos` usa AAAA-MM-DD. La fuente es declarada por quien aporta el archivo: el programa no certifica su autenticidad. Las claves de `datos` dependen del puesto y están definidas en `motor_departamentos.py`.

Los puestos técnico y patrones reciben `technical.csv` o `patterns.csv` junto a `technical.meta.json` o `patterns.meta.json`:

```json
{
  "fuente": null,
  "fecha_datos": null,
  "ticker": null,
  "moneda": null
}
```

El CSV debe tener Date,Open,High,Low,Close,Volume, orden ascendente y sesiones cerradas. La fecha de metadatos debe coincidir con la última sesión cerrada. Se requieren 260 sesiones para técnico y 500 para patrones.

Abre `Actualizar_Oficina.bat` para procesar la bandeja. Para vigilancia local opcional: `py -3 coordinador.py --watch`. Revisa cada 30 segundos mientras esa consola está abierta; se detiene con Ctrl+C. No trabaja con el PC apagado ni busca datos fuera de esta carpeta.
