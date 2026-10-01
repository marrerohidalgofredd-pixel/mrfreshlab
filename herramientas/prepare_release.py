from pathlib import Path
import sys, json, hashlib, shutil
source=Path('C:/Users/marre/OneDrive/Desktop/Mrfresh_Trading_Floor_v0.13')
target=Path('Mrfresh_Trading_Floor_v0.15')
sys.path.insert(0,str(source))
from respaldo import file_bytes, EXCLUDED
if target.exists(): raise SystemExit('Destination exists')
manifest={}
for p in source.rglob('*'):
    rel=p.relative_to(source)
    if not p.is_file() or any(x in EXCLUDED for x in rel.parts) or p.name.endswith(('-wal','-shm','-journal','.pyc')): continue
    data=file_bytes(p)
    dest=target/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
    manifest[rel.as_posix()]=hashlib.sha256(data).hexdigest()
(target/'CONTINUIDAD/BASE_v013_SHA256.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
draft=Path('C:/Users/marre/Documents/Codex/2026-09-29/referenced-chatgpt-conversation-this-is-an-2/work/Mrfresh_Trading_Floor_v0.14/research_lab.py')
pending=target/'CONTINUIDAD/borrador_v014';pending.mkdir()
shutil.copy2(draft,pending/'research_lab.py')
shutil.copy2('CONTEXTO_MRFRESHLAB.md',target/'CONTINUIDAD/CONTEXTO_MRFRESHLAB.md')
print('Copied',len(manifest),'files; consistent SQLite snapshots; v0.14 draft preserved')
