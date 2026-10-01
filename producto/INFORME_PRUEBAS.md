# Verificación v0.12

Fecha: 29 de septiembre de 2026.

- Base v0.11: 23/23 pruebas originales superadas antes de la implementación.
- v0.12: 28/28 pruebas superadas (las 23 originales y 5 nuevas).
- Verificación de contenido SHA-256: los 14 archivos originales permanecen idénticos.
- JavaScript: comprobación de sintaxis superada.
- Navegador: Edge automatizado, escritorio 1600 × 1100 y móvil 390 × 844; sin errores JavaScript.
- Comprobaciones de interfaz: diez puestos, selección de Riesgo, pausa, zoom, centrar, descarga JSON y señalización de desconexión. Sin desbordamiento horizontal en móvil.
- Revisión visual de la captura de escritorio; ajuste del encuadre isométrico para incluir las paredes.
- El ZIP excluye bases de datos generadas, cachés y archivos temporales.

Las pruebas originales cubren consenso LONG/SHORT, quórum, veto de riesgo, límites de riesgo, deduplicación, informes pendientes, persistencia de memoria, propagación a diez agentes, reuniones, rechazo de auto-voto y conflicto sin sobrescritura.

Las pruebas nuevas comprueban el contrato PAPER_ONLY, diez agentes, lecturas sin duplicados, disponibilidad de ambas vistas, coherencia del endpoint de memoria y restricción de rutas no publicadas.

El servidor se ejecutó en Windows con el Python disponible en este entorno. El lanzador BAT se revisó, pero no se probó con una instalación nueva de Python ni con doble clic en otro ordenador. El botón de pantalla completa depende de las políticas del navegador. No se afirma identidad visual píxel a píxel con las referencias: la oficina usa gráficos vectoriales interactivos propios.

## Archivos originales conservados

| Archivo | SHA-256 |
| --- | --- |
| ABRIR_MRFRESH_V011.bat | 673d9f99c43ea96ac13d7be0db9e9139f7249d4203bb671f83ebfb3f6b7fe93e |
| decision_council.py | 6e1f43d38e5af46a0456bf93b8c5808c3a1cac612fd049d0cc47e700f1494fd5 |
| demo_reports.json | 3f54cee4484e48ba47f687f2fbf8bc185e9adf17d44599a29390e6181f44c3d3 |
| demo_server.py | 6ef7f8662e30b7d23c214996d16a76e4183bd76d955cbbeeda6fa4fc456e2d63 |
| integration_v010_to_v011.py | 79e81c745692e90620f4316574b3f829b473018c5d0a5c68476f8654d8740e4b |
| integration_v09_to_v010.py | 58c50e614ce07ce0df25daa8c05ee0925341e29f268b75690cdca7c7b951721e |
| memory_network.py | 973d1ab57e769b017b540dbac1841ee545bce5cb710960553dc2d374f09b5e8f |
| office_state.py | 4cc4d2d2710fb5749f1ffbf410b408acfcda1f8893c74de0d594d54e91af2cea |
| oficina_v011.html | 3cfed9e03f58971f32b38aa7a69f13cf77e31140bf8761ccdb36822d65684ed8 |
| README_v0.11.md | c128031f52a37fe80c21b9f72ad91c8d1036ecce5273a66427b93fafaccf9644 |
| tests/test_decision_council.py | 9a4bec420a931a38a330e68b6aa62e467788327ff3e3c33047207e3f2d5648c0 |
| tests/test_memory_network.py | b1427c0e8832e2d0881acbfa312bf1bd83f2d1506c8027512098f5c2f87032da |
| tests/test_office_state.py | ffe63beba67f9d570305c909ac880aa10d4b2bd9cd3b007e4076b1cf60973671 |
| tests/test_v011_integration.py | 061a08f804a334b34158d9257ced6313c852f039125888bd3f1aa674ee16e1e3 |
