# MRFRESHlab v0.16 — Living Office 3D

Extrae el ZIP en una carpeta nueva y abre **ABRIR_MRFRESH_V016.bat**. Requiere Python 3.10+ y un navegador con WebGL2 (Edge/Chrome actuales). El lanzador conserva el respaldo previo, comprueba las pruebas y abre http://127.0.0.1:8765. Si el puerto está ocupado, cierra otra versión o usa `python -X utf8 server_v016.py --port 8766 --open` tras respaldar con `python -X utf8 respaldo.py`.

## Usar la oficina

- **Estado real:** diez puestos de análisis y diez salas. Un informe local validado equipa su puesto y añade un personaje. Un archivo ausente o inválido lo deja en espera. No aparecen analistas locales por informes sintéticos.
- **Previsualizar diseño completo:** muestra cómo quedaría todo equipado, con personajes y circulación ilustrativa. El aviso ámbar permanece visible. Las cifras, fichas y requisitos siguen mostrando el estado real. Esta vista no desbloquea módulos, crea datos, cambia memorias ni ejecuta operaciones.
- Selecciona una sala o un puesto en la escena o en sus tarjetas para conocer requisitos y equipo previsto. “Acercar a esta sala” enfoca su ubicación. Puedes girar arrastrando, acercar con la rueda o los botones, centrar y ocultar rótulos.
- **Pausar animación** detiene los movimientos, pero la lectura de datos continúa. Se respeta la preferencia del sistema de movimiento reducido. Los gestos de trabajo y paseos son animación ilustrativa; no son operaciones ni agentes autónomos nuevos.
- **Panel de control** conserva la oficina anterior, Council, memoria, cuentas, simulación y preparación Tradesyncer. El laboratorio histórico sigue accesible.

## Salas preparadas

| Sala | Se equipa cuando… | Equipo previsto |
|---|---|---|
| Laboratorio histórico | Hay resultados históricos válidos | Analista, escritorio doble, archivo y banco de pruebas |
| Data & Memory | El backend de memoria devuelve su estado | Racks, biblioteca y terminal |
| Decision Council | Hay quórum local válido | Mesa, pantallas y representantes ilustrativos |
| Control de riesgo | Hay análisis local de riesgo válido | Operador y control de límites; no implica autorización |
| Ejecución PAPER | Hay cuentas locales habilitadas | Consolas y operador PAPER |
| Conexiones de mercado | Se implementan y verifican adaptadores y conciliación | Terminales y rack de conexiones |
| Memoria de experiencia | Se implementa decisión→resultado→evaluación | Archivo de experiencias y puesto de evaluación |
| Tesorería | Se implementan el módulo y la conciliación | Gestor, caja de control y tablero |
| Investigación multiactivo | Se completa la comparación validada de diez acciones | Mesa de selección y pantallas comparativas |
| Cuentas de fondeo | Se implementan reglas vigentes completas y su validación | Puestos de cumplimiento |

Las cinco últimas capacidades siguen pendientes. Ningún archivo por sí solo las activa: sus requisitos incluyen desarrollar el módulo. Cada sala mantiene el espacio reservado y el equipo futuro descrito. Los diez puestos existentes sí responden automáticamente a los informes locales ya soportados por `research_bridge.py`.

## Qué incluye el diseño

Escena 3D isométrica con iluminación, sombras, suelo de baldosas/madera, tabiques de vidrio, puertas de acceso, plantas, sillones, sillas, monitores, bibliotecas, servidores y personajes articulados. Vista móvil y alternativa mediante listado/panel si WebGL2 no está disponible. Las pantallas contienen gráficos decorativos y etiquetas: no muestran precios en vivo.

La apariencia se acerca al concepto de las imágenes conservadas, pero sigue siendo una escena estilizada construida en código, no una reproducción exacta ni fotorealista. No incorpora navegación autónoma de agentes ni simulación física.

## Herramientas gratuitas

Se usa Three.js r180 (MIT), incluido localmente con licencia y hashes. Los muebles, personajes y texturas de esta versión son geometría/canvas original del proyecto. No necesita CDN, servicios de pago ni internet para dibujar la escena.

Se investigaron Blender (modelado y animación), Kenney Furniture Kit y Poly Haven (muebles/materiales CC0); no se instalaron ni incluyeron sus assets en esta entrega. Fuentes en CONTINUIDAD/HERRAMIENTAS_DISENO.md.

## Continuidad

Se conserva v0.15 completa y su ZIP. El motor de trading y las cuentas siguen en PAPER_ONLY. El servidor añade `office_world` como mapa de capacidades de solo lectura. No modifica la política de señales ni añade conexiones.

**Recordatorio pendiente:** cuando escribas «ya estoy en casa», recordarte copiar los vídeos originales al PC, guardarlos en Escritorio/MRFRESH_VIDEOS y decirnos la ruta y cuál revisar primero. Está registrado para este hilo; no es una alarma con horario.
