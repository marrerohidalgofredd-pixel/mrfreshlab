# Lector local unificado — desarrollo hacia v0.40

Actualizado 2026-10-02. n8n instalado en la carpeta local n8n-local; se conserva su cuenta y autenticación. No usar el antiguo flujo Docker como instalación activa.

Flujo existente `mrfreshPaperStatus`, ahora «MRFRESHlab — lectura unificada de investigación e histórico». Sigue siendo manual e inactivo para ejecución programada. Solo GET: identidad → comprobación estricta → replay histórico → investigación. Nunca avanza el replay ni abre operaciones.

Generar la configuración para el checkout actual mediante `python lectores.py --port 8809 --output ruta-del-flujo.json`. El generador calcula la identidad de la carpeta; no reutilizar un flujo de otro ordenador sin regenerar y verificar. Importar con la CLI oficial de la instalación local de n8n; no cambiar SQLite ni credenciales directamente.

El flujo exige service=MRFRESHlab, identidad exacta, source=local, mode=PAPER_ONLY y live_orders_enabled=false (booleano). Si falta un campo, el tipo es distinto, la identidad no coincide o el servicio está apagado, falla; no busca puertos antiguos. La identidad de carpeta evita errores de selección, no sustituye autenticación frente a un servicio malicioso.

Comprobado localmente: exportación del flujo anterior para reversión, importación sobre el mismo ID, ejecución correcta, identidad deliberadamente incorrecta rechazada mediante StopAndError, restauración del flujo correcto y segunda ejecución satisfactoria. No hace falta iniciar sesión en el navegador para esta administración local autorizada. El flujo no utiliza tareas Python de n8n.

La automatización social externa apunta también a 8809, con la misma comprobación y alternativa research-inbox si no está disponible. Sigue cada seis horas y sin avisos cuando no hay novedades útiles. Su configuración se verificó; todavía no se atribuye una ejecución programada posterior al cambio.

Servicio actual: `python iniciar.py --port 8809 --research-network`. Consulta RSS pública habilitada; trabajadores de experimentación deshabilitados por defecto. No es un feed de ejecución ni PAPER del mercado actual. No se crea ZIP al arrancar. Si cambia la carpeta o puerto, regenerar flujo, comprobarlo y actualizar la automatización explícitamente.

Evidencia local: estudios/conciliacion-20261002/LECTORES_V040.json; n8n-local/supervision_antes_v040.json (reversión), supervision_final_v040.json, execution_v040.log, guard_test.log. No publicar registros completos de n8n ni su carpeta state.

Pendiente: observar siguiente ejecución social, conciliar las últimas diferencias y retirar lectores/servicios legacy de forma controlada; verificar recuperación integrada antes de cerrar OCT-01.

Cierre2026-10-02: servicios legacy retirados, n8n reejecutado con éxito; heartbeat social atendido sin candidato nuevo. Recuperación de129archivos/11SQLite comprobada con código existente. Próximo bloque OCT-02.

## 2026-10-03 — diagnóstico actual conectado
El mismo flujo manual mrfreshPaperStatus añade GET /api/paper-readiness después de investigación. Backend8809 actualizado (PID39808), identidad conservada, RSS habilitado y trabajadores deshabilitados. La ejecución real de n8n terminó success y devolvió DIAGNOSTIC_ONLY, paper_ready=false y seis bloqueos. Cinco casos de expresión de identidad comprobados, incluidos identidad incorrecta, booleano como texto, permiso real true y campos ausentes.
Reversión: n8n-local/supervision_antes_diagnostico.json. Configuración vigente supervision.json. Evidencia sanitizada estudios/captura-btc/N8N_DIAGNOSTICO_20261003.json. Registros completos solo locales. No tareas periódicas ni avisos externos nuevos.
Decisión: n8n es apoyo opcional para programación y notificaciones; el motor de datos, validación y riesgo permanece en Python. No duplicar controles del ejecutor ni depender de n8n para autorizar operaciones. No mantener comprobaciones periódicas sin una captura sostenida que supervisar. Usar conectores existentes cuando aporten valor, sin instalar ni ampliar permisos por rutina.
