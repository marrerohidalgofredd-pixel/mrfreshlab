from pathlib import Path
import hashlib,json,sqlite3,zipfile,sys,subprocess
from contextlib import closing
root=Path('verification');root.mkdir(exist_ok=True)
for version in ['0.14','0.15']:
    archive=Path('outputs')/f'Mrfresh_Trading_Floor_v{version}.zip'
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        prefix=f'Mrfresh_Trading_Floor_v{version}/'
        manifest=json.loads(z.read(prefix+'CONTINUIDAD/MANIFIESTO_RESPALDO.json'))
        for name,sha in manifest['files'].items():assert hashlib.sha256(z.read(prefix+name)).hexdigest()==sha,name
        for n in z.namelist():
            target=(root/n).resolve()
            assert target.is_relative_to(root.resolve())
        z.extractall(root)
    folder=root/prefix
    for path in folder.rglob('*.db'):
        with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)) as db:assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    assert not (folder/'data/execution_demo.db').exists()
    print(version,'CRC +',len(manifest['files']),'SHA-256 + extracted SQLite OK',archive.stat().st_size,'bytes')
    if version=='0.15':
        code="from pathlib import Path; from respaldo import snapshot; from server_v015 import make_server; import tempfile; t=tempfile.TemporaryDirectory(); p=Path(t.name); s=make_server(0,p/'memory.db',input_dir=p/'inputs'); s.server_close(); print('Restored server startup OK'); print(snapshot(release=True))"
        subprocess.run([sys.executable,'-X','utf8','-c',code],cwd=folder,check=True)
