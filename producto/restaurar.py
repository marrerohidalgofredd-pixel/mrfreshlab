"""Verify complete archive before restoring into a NEW directory."""
import hashlib
import json
import sqlite3
import zipfile
from pathlib import Path, PurePosixPath
from contextlib import closing

def restore(archive, destination):
    destination=Path(destination).resolve()
    if destination.exists(): raise ValueError('Destino existente: elige una carpeta nueva.')
    with zipfile.ZipFile(archive) as z:
        names=z.namelist()
        if len(names)!=len(set(names)): raise ValueError('Entradas duplicadas')
        for name in names:
            parts=PurePosixPath(name).parts
            if not parts or name.startswith('/') or '\\' in name or '..' in parts or any(':' in p for p in parts):
                raise ValueError('Ruta insegura en archivo')
            if not (destination/name).resolve().is_relative_to(destination): raise ValueError('Ruta fuera de destino')
        manifests=[n for n in names if n.endswith('/CONTINUIDAD/MANIFIESTO_RESPALDO.json')]
        if len(manifests)!=1: raise ValueError('Se requiere un manifiesto único')
        name=manifests[0]; prefix=name.split('/')[0]+'/'
        manifest=json.loads(z.read(name))
        expected={prefix+p for p in manifest['files']}|{name}
        if set(names)!=expected: raise ValueError('Contenido no coincide con manifiesto')
        for rel,digest in manifest['files'].items():
            if hashlib.sha256(z.read(prefix+rel)).hexdigest()!=digest: raise ValueError(f'Hash incorrecto: {rel}')
        destination.mkdir(parents=True)
        for item in z.infolist():
            target=destination/item.filename
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(z.read(item))
    root=destination/prefix.rstrip('/')
    for p in root.rglob('*.db'):
        with closing(sqlite3.connect(p.as_uri()+'?mode=ro',uri=True)) as db:
            if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok':
                raise ValueError(f'SQLite inválido: {p.name}')
    return root

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('zip',type=Path);parser.add_argument('destino_nuevo',type=Path)
    args=parser.parse_args()
    print(restore(args.zip,args.destino_nuevo))
