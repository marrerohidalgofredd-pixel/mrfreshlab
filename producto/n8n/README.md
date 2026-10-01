# n8n — preparación, todavía no instalado

La descarga está bloqueada por la restricción de red de esta sesión. No se ejecutó instalación ni se validó el flujo dentro de n8n. Docker no está disponible en PATH. La instalación con npm está obsoleta desde n8n 3.0 según la documentación consultada; se prepara Docker.

Cuando el PC tenga Docker Desktop operativo y acceso a descargas, ejecutar INICIAR_N8N.ps1. El contenedor expone únicamente localhost:5678 y conserva su base y clave en el volumen mrfreshlab-n8n_n8n_data. No borrar ese volumen. Antes de actualizar, detener el contenedor y respaldar el volumen completo. La imagen stable se resuelve en la primera instalación; registrar su digest antes de futuras actualizaciones. Este paquete no incluye el programa n8n ni sus datos privados.

Abrir http://localhost:5678, crear la cuenta local y cargar supervision.json desde la opción de importar archivo. El flujo es manual y está inactivo. Consulta el ciclo por GET y no modifica operaciones. MRFRESH debe estar abierto en el puerto 8765.

El servidor MRFRESH escucha exclusivamente en loopback. Por ello este flujo usa http://host.docker.internal:8765, pero la accesibilidad desde Docker Desktop depende de su red. Si falla, no abrir el servidor a toda la red: mantener pendiente la conexión hasta configurar un puente local autenticado. No se afirma que Docker alcance este endpoint en este PC. El estado de integración continúa PENDIENTE DE PRUEBA.

Fuentes oficiales consultadas:
- https://docs.n8n.io/deploy/host-n8n/install-options/install-with-npm
- https://docs.n8n.io/deploy/host-n8n/install-options/install-with-docker
- https://docs.n8n.io/deploy/host-n8n/configure-n8n/basic-configuration/use-environment-variables/deployment

Uso previsto: supervisión del estado, recopilar resultados y preparar avisos locales. Sin claves de brokers, sin órdenes reales, sin envío de mensajes a terceros.
