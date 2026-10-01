"""Verified, additive local snapshots. No deletions and no network access."""
from __future__ import annotations
import hashlib
import json
import sqlite3
import tempfile
import zipfile
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXCLUDED = {'RESPALDOS', 'dist', '__pycache__', '.git', '.venv', 'node_modules', 'runtime'}

def file_bytes(path):
    if path.suffix in ('.db', '.sqlite', '.sqlite3'):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / 'snapshot.db'
            with closing(sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)) as source:
                with closing(sqlite3.connect(target)) as dest:
                    source.backup(dest)
                    if dest.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
                        raise ValueError(f'Base SQLite invÃ¡lida: {path.name}')
            return target.read_bytes()
    before = path.stat()
    data = path.read_bytes()
    after = path.stat()
    if (before.st_mtime_ns, before.st_size) != (after.st_mtime_ns, after.st_size):
        raise ValueError(f'Archivo modificado durante respaldo: {path.name}. Cierra la aplicaciÃ³n y reintenta.')
    return data

def snapshot(root=ROOT, *, release=False):
    root = Path(root).resolve()
    version_file = root / 'VERSION.json'
    version = json.loads(version_file.read_text(encoding='utf-8-sig'))['version'] if version_file.exists() else '0.13'
    if not isinstance(version, str) or any(c not in '0123456789.' for c in version):
        raise ValueError('Versión inválida en VERSION.json')
    now = datetime.now(timezone.utc)
    directory = root / ('dist' if release else 'RESPALDOS')
    directory.mkdir(exist_ok=True)
    name = f'Mrfresh_Trading_Floor_v{version}_{now.strftime("%Y%m%dT%H%M%S_%fZ")}.zip'
    final = directory / name
    temporary = final.with_suffix('.partial')
    manifest = {'version': version, 'created_at': now.isoformat(), 'files': {},
                'excluded': sorted(EXCLUDED), 'sqlite': 'consistent backup per database',
                'note': 'Cerrar otras instancias para coherencia global entre archivos.'}
    with zipfile.ZipFile(temporary, 'x', zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(root.rglob('*')):
            relative = path.relative_to(root)
            if not path.is_file() or any(p in EXCLUDED for p in relative.parts):
                continue
            if path.is_symlink() or not path.resolve().is_relative_to(root):
                raise ValueError(f'Enlace fuera del proyecto: {relative}')
            if relative.as_posix() == 'CONTINUIDAD/MANIFIESTO_RESPALDO.json':
                continue
            if path.suffix in ('.pyc', '.partial') or path.name.endswith(('-wal', '-shm', '-journal')):
                continue
            data = file_bytes(path)
            manifest['files'][relative.as_posix()] = hashlib.sha256(data).hexdigest()
            archive.writestr(root.name + '/' + relative.as_posix(), data)
        archive.writestr(root.name + '/CONTINUIDAD/MANIFIESTO_RESPALDO.json', json.dumps(manifest, ensure_ascii=False, indent=2))
    with zipfile.ZipFile(temporary) as archive:
        if archive.testzip() is not None:
            raise ValueError('FallÃ³ la verificaciÃ³n del ZIP')
        for name, digest in manifest['files'].items():
            if hashlib.sha256(archive.read(root.name + '/' + name)).hexdigest() != digest:
                raise ValueError(f'FallÃ³ la comprobaciÃ³n de {name}')
    temporary.replace(final)
    return final

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--release', action='store_true')
    args = parser.parse_args()
    print(snapshot(release=args.release))
