# Entrega v0.15 — Execution & Accounts

29 de septiembre de 2026. Se completó primero v0.14 (79 pruebas y ZIP verificado) conforme a la corrección del usuario: «Termina el v0.14 para que tengamos esa versión terminada, retoma desde el punto que lo dejaste y luego implementa lo nuevo». Después se añadió esta capa sobre esa entrega.

Implementado: cuentas/grupos líder-seguidoras PAPER, ratios y mapeos de contrato, costes, controles por cuenta, aprobación explícita de Riesgo, Council, bloqueo por entorno, idempotencia, reservas de riesgo abierto, operaciones SQLite atómicas, cierres y eventos persistentes, panel integrado, demo aislada y exportación de referencia manual Tradesyncer. Adaptadores Binance/MT5/Futures bloqueados. No hay conexión al servicio externo.

La conversación móvil decía haber creado otra v0.12 Execution & Accounts y 30 tests sin disponer del ZIP original. No se recuperó su código. Esta implementación se hizo desde los requisitos y la documentación oficial sobre la base real del PC; no se atribuyen a ella esas pruebas antiguas.

Validación actual: 76 tests en tests/ (49 heredados de v0.14, 21 de ejecución y 6 de servidor v0.15) + 30 core_v09 = 106. Incluye LONG/SHORT, costes, mapeo NQ/MNQ, límites agregados, fallo de seguidora bloqueando grupo, caducidad y símbolo, veto y aprobación, kill switch persistente, cierre bajo bloqueo, repetición tras reinicio, concurrencia, rollback de cierres incompletos, cambio UTC, configuración inmutable, bloqueo de adaptadores reales y separación local/demo.

Edge headless: diez agentes; demo de tres cuentas; bloqueo/desbloqueo; ciclo con saldos netos 50185/50036/50018 USD virtuales; persistencia al recargar; repetición rechazada; laboratorio v0.14 con 16 filas; móvil 390px sin desbordamiento; sin errores JavaScript. Imagen inspeccionada. Sintaxis JS comprobada. No se probó instalación en otra máquina; pasos del lanzador comprobados por separado.

Los 111 archivos copiados de v0.13 coinciden en SHA-256 con la instantánea inicial salvo VERSION.json y los dos documentos de continuidad actualizados. Los motores, vistas originales y bases copiadas no se cambiaron. Las pruebas usaron bases temporales; no se empaquetan saldos de demo ejecutada. El ZIP v0.14 queda preservado dentro de continuidad.

Pendientes: política validada research→votos; datos actuales; diez acciones; experiencia y animaciones; conectores reales y conciliación; reglas completas/vigentes de firmas; valoración flotante; stops automáticos; gestión/migración de perfiles existentes. Mantener PAPER_ONLY. El siguiente trabajo acordado es revisar los vídeos del usuario, aún no recibidos.

Empaquetado: respaldo.py verifica CRC y hashes SHA-256 de cada entrada; restauración y lectura de manifiesto comprobadas. Memoria/datos originales del Escritorio intactos. Todas las nuevas funciones están en archivos adicionales.
