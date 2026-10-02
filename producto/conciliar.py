"""Offline reconciliation into a new copy; preserve variants and never overwrite state."""
import hashlib, json, sqlite3, tempfile
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from operacion import InstanceLock

SOURCES=(('research_desk.db','proposals','research'),('news_context.db','headlines','news'),('news_context.db','feed_status',None))
PRE_EXECUTION={'INBOX','NEEDS_REVIEW','NEEDS_IMPLEMENTATION','NEEDS_DATA'}
def digest(data):return hashlib.sha256(data).hexdigest()
def reconcile(root, origins):
    root=Path(root).resolve()
    if any(Path(p).resolve()==root for p in origins):raise ValueError('No importar la copia sobre sí misma')
    if not (root/'data/research_desk.db').is_file() or not (root/'data/news_context.db').is_file():raise ValueError('Destino debe ser una copia inicializada')
    with InstanceLock(root):
        prepared=[];snapshots=[];missing=[]
        evidence=root/'CONTINUIDAD/conciliacion';evidence.mkdir(parents=True,exist_ok=True)
        for origin in origins:
            origin=Path(origin).resolve()
            for filename in sorted({s[0] for s in SOURCES}):
                path=origin/'data'/filename
                if not path.exists():missing.append(str(path));continue
                with tempfile.TemporaryDirectory() as tmp:
                    copied=Path(tmp)/filename
                    with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as src, closing(sqlite3.connect(copied)) as dst:
                        src.backup(dst)
                        if dst.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise ValueError('Origen SQLite dañado')
                        for dbname,table,target in SOURCES:
                            if dbname!=filename:continue
                            schema=dst.execute(f'PRAGMA table_info({table})').fetchall()
                            expected=['source','payload'] if table=='feed_status' else ['id','payload']
                            if [c[1] for c in schema]!=expected:raise ValueError('Esquema no compatible: '+table)
                            for identity,payload in dst.execute(f'SELECT * FROM {table}'):
                                value=json.loads(payload)
                                if not isinstance(identity,str) or not identity or not isinstance(value,dict):raise ValueError('Registro inválido')
                                if table!='feed_status' and value.get('id')!=identity:raise ValueError('Identidad de payload no coincide')
                                if table=='headlines' and (not isinstance(value.get('url'),str) or digest(value['url'].encode())!=identity):raise ValueError('Identidad de noticia no coincide con URL')
                                prepared.append((str(origin),filename,table,target,identity,payload,value))
                    raw=copied.read_bytes();sha=digest(raw)
                    dest=evidence/f'{origin.name}_{filename}_{sha[:16]}.sqlite'
                    if dest.exists() and digest(dest.read_bytes())!=sha:raise ValueError('Colisión de archivo')
                    if not dest.exists():dest.write_bytes(raw)
                    snapshots.append({'origin':str(origin),'file':filename,'sha256':sha,'snapshot':str(dest.relative_to(root))})
        counters={'inserted_proposals':0,'inserted_headlines':0,'variants_archived':0,'same':0,'deferred':0,'new_provenance':0}
        with closing(sqlite3.connect(root/'data/reconciliation.db',timeout=10)) as db:
            db.execute('PRAGMA journal_mode=DELETE')
            db.execute('ATTACH DATABASE ? AS research',(str(root/'data/research_desk.db'),))
            db.execute('ATTACH DATABASE ? AS news',(str(root/'data/news_context.db'),))
            for name in ('research','news'):
                if db.execute(f'PRAGMA {name}.journal_mode').fetchone()[0].lower()=='wal':raise ValueError('Destino WAL: cerrar y preparar copia antes de conciliar')
            db.execute('CREATE TABLE IF NOT EXISTS observations(origin TEXT, source_file TEXT, source_table TEXT, identity TEXT, payload_hash TEXT, payload TEXT, disposition TEXT, first_seen TEXT, PRIMARY KEY(origin,source_file,source_table,identity,payload_hash))')
            db.commit();db.execute('BEGIN IMMEDIATE')
            try:
                for origin,filename,table,target,identity,payload,value in prepared:
                    sha=digest(payload.encode());disposition='ARCHIVED_STATUS'
                    if target:
                        previous=db.execute(f'SELECT payload FROM {target}.{table} WHERE id=?',(identity,)).fetchone()
                        if previous:
                            if previous[0]==payload:disposition='ALREADY_PRESENT';counters['same']+=1
                            else:disposition='VARIANT_PRESERVED';counters['variants_archived']+=1
                        elif table=='proposals' and value.get('state') not in PRE_EXECUTION:
                            disposition='DEFERRED_LINKED_STATE';counters['deferred']+=1
                        elif table=='proposals' and (value.get('job_id') or value.get('catalog_id') or value.get('live_enabled')):
                            disposition='DEFERRED_LINKED_STATE';counters['deferred']+=1
                        else:
                            db.execute(f'INSERT INTO {target}.{table} VALUES(?,?)',(identity,payload))
                            disposition='INSERTED';counters['inserted_'+table]+=1
                    changed=db.execute('INSERT OR IGNORE INTO observations VALUES(?,?,?,?,?,?,?,?)',(origin,filename,table,identity,sha,payload,disposition,datetime.now(timezone.utc).isoformat())).rowcount
                    counters['new_provenance']+=changed
                db.commit()
            except BaseException:db.rollback();raise
        result={'at':datetime.now(timezone.utc).isoformat(),'policy':'APPEND_ONLY_NO_OVERWRITE_V1','counts':counters,'snapshots':snapshots,'missing_sources':missing,'live_orders_enabled':False,'notes':['Copia consistente por SQLite; no instantánea global entre servicios.','Estados RSS antiguos se archivan; no sustituyen salud de lectores actuales.','Variantes de una misma identidad se conservan en reconciliation.db; nunca se resuelven sobrescribiendo.','No se importan settings, saldos, órdenes, trabajos ni aprobaciones.','Reejecutar antes del cambio de lectores si los orígenes siguen activos.']}
        report=evidence/f'report_{datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")}.json'
        report.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        return result

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('origins',nargs='+',type=Path);args=parser.parse_args()
    print(json.dumps(reconcile(Path(__file__).resolve().parent,args.origins)['counts']))
