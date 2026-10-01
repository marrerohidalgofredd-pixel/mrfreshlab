# MRFRESHlab v0.30

Abrir ABRIR_MRFRESH.bat. Python 3.10+ requerido. Puerto local 8805; pantalla /sistema identifica versión, carpeta, origen, bases y procesos de trabajo habilitados. Ctrl+C detiene el servicio. Volver a abrir reinicia desde las mismas bases.

El lanzador toma un bloqueo exclusivo de carpeta, reserva el puerto y crea respaldo verificado antes de abrir bases. Un puerto ocupado o una segunda instancia impiden arrancar. No ejecuta toda la suite ni recalcula laboratorio en cada apertura. Pruebas completas se ejecutan al entregar.

Arranque estándar de revisión: cola/investigación y consulta RSS detenidas; no se pierden sus registros. Para habilitar expresamente trabajo histórico usar `python -X utf8 iniciar.py --workers --research-network`. No equivale a datos de mercado actuales ni trading real. La interfaz histórica heredada puede mostrar preferencias de automatización guardadas: /sistema indica si existen trabajadores activos en esta instancia.

Las bases activas son la copia consistente por SQLite de v0.29. No se garantiza instantánea global entre bases del origen en ejecución. Se preservan además snapshots separados de v0.17, v0.21 y v0.29 en CONTINUIDAD/bases_anteriores. No se importan balances, campañas ni propuestas entre versiones automáticamente. INVENTARIO_v030.json conserva procedencia, conteos y hashes. n8n y búsqueda social aún apuntan a versiones antiguas: consolidación semántica pendiente.

Restaurar: `python -X utf8 restaurar.py ruta_al_respaldo.zip carpeta_nueva`. Rechaza destino existente, rutas inseguras y hashes incorrectos. Usar el lanzador de la carpeta restaurada en puerto libre, por ejemplo `python iniciar.py --port 8810`. No arrancar simultáneamente dos copias habilitando trabajadores sobre el mismo proyecto de investigación. Las copias tienen bases independientes.

Los archivos Python de servidores anteriores se conservan como historia; no invocarlos directamente sobre esta copia. Usar ABRIR_MRFRESH.bat. No hay bróker conectado ni órdenes reales.

Actualización: los lanzadores ABRIR_MRFRESH_V*.bat incluidos en esta copia redirigen al lanzador único v0.30. Los originales permanecen en las versiones anteriores.
