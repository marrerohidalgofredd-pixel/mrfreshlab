# v0.16 — verificación y continuidad

Nueva oficina 3D estilizada basada en las referencias originales. Diez puestos existentes y diez salas, incluidas las funciones pendientes como espacios reservados. Ocupación de puestos vinculada a informes locales válidos; laboratorios/memoria/cuentas/quórum usan señales explícitas del backend. Las funciones no implementadas permanecen reservadas. Vista de diseño completa exclusivamente visual.

113 pruebas: 83 en tests/ (76 heredadas + 7 nuevas) y 30 core_v09. Comprueban estados pendientes, activación/retracción, exclusión de demos, requisitos de módulos futuros, conservación del estado, quórum y rutas/recursos locales.

Navegador Edge: sin errores JS; diez salas y diez puestos; preview sin cambios en Council/memoria/cuentas; archivo macro válido en carpeta temporal crea personaje, archivo inválido lo retira; cámara/selección/pausa; preferencia de movimiento reducido; 390px sin desbordamiento; panel anterior disponible; desconexión retira ocupación activa. Escena y captura móvil revisadas. Se probó la exportación/servidor existentes mediante sus pruebas heredadas. No se ha probado en otro PC ni en todos los modelos de GPU.

Render con Three.js r180 descargado del repositorio oficial y empaquetado offline. No hay Blender instalado ni assets externos comerciales. Modelos y texturas creados en código; animaciones ilustrativas. Las pantallas no representan cotizaciones de mercado. La vista es isométrica estilizada, no fotorealista.

Petición nueva conservada: diseñar espacios faltantes como oficinas vacías que reciban personajes o equipamiento cuando estén disponibles los datos/capacidades. Recordatorio condicionado «ya estoy en casa»: pasar vídeos al PC y dar ruta. Ver RECORDATORIO_VIDEOS.md.

Motor v0.15 y entregas anteriores conservados. PAPER_ONLY y separación de demo vigentes. Paquete con respaldo.py, CRC y SHA-256; restauración y SQLite verificados. Los perfiles/cuentas originales no se modificaron. Las pruebas de datos usaron carpetas temporales.
