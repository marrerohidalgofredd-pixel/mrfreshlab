from pathlib import Path
import shutil,sqlite3
from contextlib import closing
src=Path('Mrfresh_Trading_Floor_v0.20');dst=Path('Mrfresh_Trading_Floor_v0.21')
assert not dst.exists()
for f in src.rglob('*'):
    rel=f.relative_to(src)
    if any(x in {'dist','RESPALDOS','__pycache__','.git'} for x in rel.parts) or not f.is_file() or f.name.endswith(('-wal','-shm','-journal')):continue
    out=dst/rel;out.parent.mkdir(parents=True,exist_ok=True)
    if f.suffix in ('.db','.sqlite','.sqlite3'):
        with closing(sqlite3.connect(f.resolve().as_uri()+'?mode=ro',uri=True)) as a,closing(sqlite3.connect(out)) as b:a.backup(b)
    else:shutil.copy2(f,out)
print(dst)




