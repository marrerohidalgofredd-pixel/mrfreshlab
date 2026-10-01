from pathlib import Path
from contextlib import closing
import sys,json,hashlib,shutil,zipfile,tempfile,sqlite3
p=Path('Mrfresh_Trading_Floor_v0.17');base=Path('Mrfresh_Trading_Floor_v0.16')
excluded={'RESPALDOS','dist','__pycache__','.git','.venv','node_modules'}
hashes={f.relative_to(base).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in base.rglob('*') if f.is_file() and not any(x in excluded for x in f.relative_to(base).parts)}
changed=[n for n,h in hashes.items() if not (p/n).exists() or hashlib.sha256((p/n).read_bytes()).hexdigest()!=h]
assert set(changed)=={'VERSION.json','CONTINUIDAD/ESTADO_PROYECTO.md','CONTINUIDAD/PROGRESO_ACTUAL.json'},changed
(p/'CONTINUIDAD/BASE_v016_SHA256.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
for name in ['v017-ciclo.png','v017-mobile.png']:shutil.copy2(name,p/'CONTINUIDAD'/name)
sys.path.insert(0,str(p.resolve()));from respaldo import snapshot
archive=snapshot(p,release=True);dest=Path('outputs/Mrfresh_Trading_Floor_v0.17.zip');shutil.copy2(archive,dest)
with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None;prefix=p.name+'/';m=json.loads(z.read(prefix+'CONTINUIDAD/MANIFIESTO_RESPALDO.json'))
        for name,digest in m['files'].items():assert hashlib.sha256(z.read(prefix+name)).hexdigest()==digest,name
        for name in z.namelist():assert (Path(tmp)/name).resolve().is_relative_to(Path(tmp).resolve())
        z.extractall(tmp)
    for dbpath in (Path(tmp)/p.name).rglob('*.db'):
        with closing(sqlite3.connect(dbpath.resolve().as_uri()+'?mode=ro',uri=True)) as db:assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
digest=hashlib.sha256(dest.read_bytes()).hexdigest();dest.with_suffix('.zip.sha256').write_text(digest+'  '+dest.name+'\n')
print('Base unchanged except version/continuity. ZIP CRC, hashes and restored SQLite OK:',len(m['files']),'files',digest)
with Path('CONTEXTO_MRFRESHLAB.md').open('a',encoding='utf-8') as f:f.write('\n## v0.17 — circuito PAPER histórico terminado\nPanel /ciclo con reglas técnicas, Council, Riesgo, ejecución histórica y experiencias persistentes, separado de cuentas y datos actuales. 124 pruebas y navegador comprobados; ZIP outputs/Mrfresh_Trading_Floor_v0.17.zip verificado. n8n preparado en n8n/, NO instalado por restricción de descarga y falta de Docker; flujo NO probado. Animación del ciclo en oficina pendiente. Vídeos cuando diga «ya estoy en casa».\n')
