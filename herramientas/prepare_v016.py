from pathlib import Path
import sys, shutil, hashlib, json
source=Path('Mrfresh_Trading_Floor_v0.15').resolve();target=Path('Mrfresh_Trading_Floor_v0.16')
sys.path.insert(0,str(source));from respaldo import file_bytes,EXCLUDED
if target.exists():raise SystemExit('Already exists')
manifest={}
for p in source.rglob('*'):
    rel=p.relative_to(source)
    if not p.is_file() or any(x in EXCLUDED for x in rel.parts) or p.name.endswith(('-wal','-shm','-journal','.pyc')):continue
    data=file_bytes(p);dest=target/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
    manifest[rel.as_posix()]=hashlib.sha256(data).hexdigest()
(target/'CONTINUIDAD/BASE_v015_SHA256.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
shutil.copy2('outputs/Mrfresh_Trading_Floor_v0.15.zip',target/'CONTINUIDAD/versiones_originales/Mrfresh_Trading_Floor_v0.15.zip')
(target/'vendor').mkdir(exist_ok=True)
reminder='Cuando el usuario escriba «ya estoy en casa», recordarle pasar los vídeos originales del móvil al PC por USB o OneDrive, guardarlos en Escritorio/MRFRESH_VIDEOS y decirnos la ruta y cuál revisar primero. Revisarlos individualmente y reunir propuestas priorizadas. Recordatorio condicionado a su mensaje en este hilo; no notificación horaria.\n'
(target/'CONTINUIDAD/RECORDATORIO_VIDEOS.md').write_text(reminder,encoding='utf-8')
with Path('CONTEXTO_MRFRESHLAB.md').open('a',encoding='utf-8') as f:f.write('\n## Recordatorio pendiente\n'+reminder)
print('v0.16 workspace prepared:',len(manifest),'files')
