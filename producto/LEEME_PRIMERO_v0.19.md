# MRFRESHlab v0.19

Abrir ABRIR_MRFRESH_V019.bat (Python 3.10+). Panel: http://127.0.0.1:8783/experimentos.

1. Crear lote de 12 añade las variantes pendientes.
2. Iniciar / reanudar calcula cuatro escenarios por variante.
3. Ver ficha muestra resultados y configuración. Pausar y Cancelar pendientes actúan entre variantes. Cancelación definitiva del lote: no se restaura al pulsar Crear.
4. Al reiniciar, los resultados continúan guardados y la cola queda pausada.

La búsqueda está limitada a tres distancias de stop de cuatro reglas existentes. No construye estrategias arbitrarias ni opera. No hay promoción automática. Catálogo, ciclo PAPER y oficina siguen disponibles; las versiones anteriores se conservan. n8n no cambia su conexión previa.

Detalle de verificación y límites: CONTINUIDAD/PRUEBAS_v019.md. EXPORTAR_PROGRESO.bat crea respaldo verificado. La cola se entrega vacía; el lote mostrado en las capturas se ejecutó en una base temporal.
