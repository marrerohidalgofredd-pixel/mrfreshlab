from pathlib import Path
import json,hashlib,sys,shutil,zipfile,sqlite3,tempfile
from contextlib import closing
p=Path('Mrfresh_Trading_Floor_v0.16').resolve()
js=p/'office_world.js';s=js.read_text(encoding='utf-8').replace("if(preview){const lounge=roomViews.get('multi_activo').dynamic;","if(preview && roomViews.has('multi_activo')){const lounge=roomViews.get('multi_activo').dynamic;")
s=s.replace("world=next;applyWorld();", "if(world && next.staff.some(s=>!s.occupied&&world.staff.find(old=>old.key===s.key)?.occupied))$('eventBubble').hidden=true;world=next;applyWorld();")
js.write_text(s,encoding='utf-8')
readme='''# MRFRESHlab v0.16 — Living Office 3D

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
'''
(p/'LEEME_PRIMERO_v0.16.md').write_text(readme,encoding='utf-8')
sources='''# Herramientas gratuitas evaluadas — 29 septiembre 2026

- Three.js — MIT, render y animación 3D en navegador. https://threejs.org/license/ y https://threejs.org/manual/pages/animation-system.html . Incluido r180 desde https://github.com/mrdoob/three.js/tree/r180 con LICENSE y hashes en vendor/PROVENANCE.json. No se afirma que sea la última versión.
- Blender — software libre GPL para modelado y animación, https://www.blender.org/about/license/ . No instalado ni utilizado en esta entrega.
- Kenney Furniture Kit — 140 modelos, CC0, descarga gratuita, https://kenney.nl/assets/furniture-kit . Evaluado como recurso futuro, sin assets incorporados.
- Poly Haven — materiales, HDRI y modelos CC0, https://polyhaven.com/license y https://polyhaven.com/about-contact . Evaluado para acabados futuros, sin assets incorporados.

Selección: Three.js local y geometría/texturas generadas por código, para mantener las salas, herramientas y personajes modificables y vinculados al backend. No se hicieron compras ni se usó generación de imágenes de pago.

Sobre el modo de trabajo: se consultó la guía oficial https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex . No se creó un Goal, dado que el usuario preguntó si era necesario y se continuó con la solicitud normal y una entrega verificable.
'''
(p/'CONTINUIDAD/HERRAMIENTAS_DISENO.md').write_text(sources,encoding='utf-8')
report='''# v0.16 — verificación y continuidad

Nueva oficina 3D estilizada basada en las referencias originales. Diez puestos existentes y diez salas, incluidas las funciones pendientes como espacios reservados. Ocupación de puestos vinculada a informes locales válidos; laboratorios/memoria/cuentas/quórum usan señales explícitas del backend. Las funciones no implementadas permanecen reservadas. Vista de diseño completa exclusivamente visual.

113 pruebas: 83 en tests/ (76 heredadas + 7 nuevas) y 30 core_v09. Comprueban estados pendientes, activación/retracción, exclusión de demos, requisitos de módulos futuros, conservación del estado, quórum y rutas/recursos locales.

Navegador Edge: sin errores JS; diez salas y diez puestos; preview sin cambios en Council/memoria/cuentas; archivo macro válido en carpeta temporal crea personaje, archivo inválido lo retira; cámara/selección/pausa; preferencia de movimiento reducido; 390px sin desbordamiento; panel anterior disponible; desconexión retira ocupación activa. Escena y captura móvil revisadas. Se probó la exportación/servidor existentes mediante sus pruebas heredadas. No se ha probado en otro PC ni en todos los modelos de GPU.

Render con Three.js r180 descargado del repositorio oficial y empaquetado offline. No hay Blender instalado ni assets externos comerciales. Modelos y texturas creados en código; animaciones ilustrativas. Las pantallas no representan cotizaciones de mercado. La vista es isométrica estilizada, no fotorealista.

Petición nueva conservada: diseñar espacios faltantes como oficinas vacías que reciban personajes o equipamiento cuando estén disponibles los datos/capacidades. Recordatorio condicionado «ya estoy en casa»: pasar vídeos al PC y dar ruta. Ver RECORDATORIO_VIDEOS.md.

Motor v0.15 y entregas anteriores conservados. PAPER_ONLY y separación de demo vigentes. Paquete con respaldo.py, CRC y SHA-256; restauración y SQLite verificados. Los perfiles/cuentas originales no se modificaron. Las pruebas de datos usaron carpetas temporales.
'''
(p/'CONTINUIDAD/PRUEBAS_v016.md').write_text(report,encoding='utf-8')
with (p/'CONTINUIDAD/ESTADO_PROYECTO.md').open('a',encoding='utf-8') as f:f.write('\n\n'+report)
progress=json.loads((p/'CONTINUIDAD/PROGRESO_ACTUAL.json').read_text(encoding='utf-8'));progress.update(version='0.16',visual_design='3D isometric office; real-state rooms + read-only complete-design preview',tests={'integration_memory_lab_execution_office':83,'legacy_core':30},next='User visual feedback; videos when user says ya estoy en casa')
progress['implemented']+=['Three.js 3D office','10 reserved/equipped rooms','report-driven staff occupancy','read-only design preview']
(p/'CONTINUIDAD/PROGRESO_ACTUAL.json').write_text(json.dumps(progress,indent=2,ensure_ascii=False),encoding='utf-8')
for name in ['v016-real.png','v016-design.png','v016-office-closeup.png','v016-mobile.png']:
    if Path(name).exists():shutil.copy2(name,p/'CONTINUIDAD'/name)
base=json.loads((p/'CONTINUIDAD/BASE_v015_SHA256.json').read_text());changed=[n for n,h in base.items() if hashlib.sha256((p/n).read_bytes()).hexdigest()!=h]
assert set(changed)=={'VERSION.json','CONTINUIDAD/ESTADO_PROYECTO.md','CONTINUIDAD/PROGRESO_ACTUAL.json'},changed
sys.path.insert(0,str(p));from respaldo import snapshot
archive=snapshot(p,release=True);dest=Path('outputs/Mrfresh_Trading_Floor_v0.16.zip');shutil.copy2(archive,dest)
with tempfile.TemporaryDirectory() as d:
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None;prefix=p.name+'/';m=json.loads(z.read(prefix+'CONTINUIDAD/MANIFIESTO_RESPALDO.json'))
        for name,digest in m['files'].items():assert hashlib.sha256(z.read(prefix+name)).hexdigest()==digest,name
        for name in z.namelist():assert (Path(d)/name).resolve().is_relative_to(Path(d).resolve())
        z.extractall(d)
    for dbpath in (Path(d)/p.name).rglob('*.db'):
        with closing(sqlite3.connect(dbpath.resolve().as_uri()+'?mode=ro',uri=True)) as db:assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
print('ZIP CRC,',len(m['files']),'hashes, restoration, SQLite OK:',dest,hashlib.sha256(dest.read_bytes()).hexdigest())
with Path('CONTEXTO_MRFRESHLAB.md').open('a',encoding='utf-8') as f:f.write('\n## v0.16 terminada\nOficina 3D con Three.js local; diez salas (incluidas futuras) y diez puestos con ocupación por datos. Preview visual separado del estado real. 113 tests, validación navegador y ZIP verificado. Entrega outputs/Mrfresh_Trading_Floor_v0.16.zip. Recordar vídeos cuando el usuario escriba «ya estoy en casa».\n')
