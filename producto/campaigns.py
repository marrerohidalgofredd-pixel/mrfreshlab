"""Persistent research ledger. Application gate, not a filesystem security boundary."""
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import uuid
from research_lab import Config, SOURCE, simulate
from temporal_validation import PROTOCOL, candidates, digest, plan, validate_candidates

ROOT = Path(__file__).resolve().parent


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def now():
    return datetime.now(timezone.utc).isoformat()


def code_hash():
    return digest({name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
                   for name in ('campaigns.py', 'research_lab.py', 'temporal_validation.py', 'research_gap.py', 'campaign_gap.py')})


def text(value, label):
    if not isinstance(value, str) or not value.strip() or len(value) > 1000:
        raise ValueError(label+' requerido (máximo 1000 caracteres)')
    return value.strip()


class Campaigns:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as db:
            db.executescript('''
            CREATE TABLE IF NOT EXISTS campaigns(
              id TEXT PRIMARY KEY, created TEXT NOT NULL, title TEXT NOT NULL,
              manifest TEXT NOT NULL, manifest_hash TEXT NOT NULL,
              dataset TEXT NOT NULL, status TEXT NOT NULL, finalist TEXT);
            CREATE TABLE IF NOT EXISTS attempts(
              id TEXT PRIMARY KEY, campaign TEXT NOT NULL, request TEXT NOT NULL,
              phase TEXT NOT NULL, candidate TEXT NOT NULL, status TEXT NOT NULL,
              started TEXT NOT NULL, ended TEXT, result TEXT, error TEXT,
              UNIQUE(campaign,request));
            CREATE TABLE IF NOT EXISTS final_access(
              campaign TEXT PRIMARY KEY, instrument TEXT NOT NULL,
              start TEXT NOT NULL, end TEXT NOT NULL, attempt TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS events(
              seq INTEGER PRIMARY KEY AUTOINCREMENT, campaign TEXT NOT NULL,
              time TEXT NOT NULL, kind TEXT NOT NULL, detail TEXT NOT NULL);
            ''')

    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.path, timeout=30)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def event(self, db, campaign, kind, detail):
        db.execute('INSERT INTO events(campaign,time,kind,detail) VALUES(?,?,?,?)',
                   (campaign, now(), kind, encode(detail)))

    def create(self, title, source, instrument, provenance, *, items=None, final_usage='unknown', gap_policy=None):
        title=text(title,'Nombre'); instrument=text(instrument,'Instrumento').upper()
        provenance=text(provenance,'Procedencia')
        if final_usage not in ('unknown','reused','declared_unused'):
            raise ValueError('Estado de uso final inválido')
        items=candidates() if items is None else items
        validate_candidates(items)
        raw=Path(source).read_bytes(); data=json.loads(raw)
        if gap_policy is None:
            schedule=plan(data)
        else:
            from campaign_gap import POLICY_60, gap_plan, validate_policy
            validate_policy(data,gap_policy)
            schedule=gap_plan(data, POLICY_60) if gap_policy['id']==POLICY_60 else gap_plan(data)
        manifest={'protocol':PROTOCOL if gap_policy is None else ('GAP_DIAGNOSTIC_V2_60M' if gap_policy['id']=='GAP_DIAGNOSTIC_V2_60M' else 'LEGACY-GAP-DIAGNOSTIC-48M'), 'instrument':instrument,
                  'provenance':provenance, 'source_sha256':hashlib.sha256(raw).hexdigest(),
                  'data_hash':digest(data), 'code_hash':code_hash(), 'plan':schedule,
                  'candidates':items, 'budget':len(items), 'final_usage':final_usage,
                  'scope':'diagnostic only; no A-03 approval; no live orders', 'gap_policy':gap_policy}
        cid=uuid.uuid4().hex
        state='RESEARCH' if schedule['windows'] else 'INSUFFICIENT'
        with self.connection() as db:
            db.execute('INSERT INTO campaigns VALUES(?,?,?,?,?,?,?,NULL)',
                       (cid,now(),title,encode(manifest),digest(manifest),encode(data),state))
            self.event(db,cid,'CREATED',{'manifest_hash':digest(manifest),'status':state})
        return cid

    def create_current(self, title):
        return self.create(title,SOURCE,'BTCUSDT / BINANCE SPOT / 1H',
                           'Histórico recuperado de v0.9; proveedor no vuelto a verificar',final_usage='reused')

    def _get(self, db, cid):
        row=db.execute('SELECT * FROM campaigns WHERE id=?',(cid,)).fetchone()
        if row is None: raise ValueError('Campaña desconocida')
        manifest=json.loads(row['manifest'])
        if digest(manifest)!=row['manifest_hash']: raise ValueError('Manifiesto alterado')
        if manifest['code_hash']!=code_hash(): raise ValueError('Código cambiado; campaña histórica de solo lectura')
        return row,manifest

    def freeze(self, cid, finalist, reason):
        reason=text(reason,'Motivo de elección')
        with self.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            row,m=self._get(db,cid)
            if m.get('gap_policy') is not None:raise ValueError('Protocolo de huecos solo diagnóstico: no permite finalista')
            if row['status']!='RESEARCH': raise ValueError('Campaña no disponible para fijar finalista')
            if finalist not in [i['id'] for i in m['candidates']]: raise ValueError('Candidata no registrada')
            for item in m['candidates']:
                attempt=db.execute("SELECT status FROM attempts WHERE campaign=? AND candidate=? AND phase='validation' ORDER BY started DESC LIMIT 1",(cid,item['id'])).fetchone()
                if not attempt or attempt['status'] not in ('COMPLETED','FAILED'):
                    raise ValueError('Falta documentar la validación de todas las candidatas')
                if item['id']==finalist and attempt['status']!='COMPLETED':
                    raise ValueError('La finalista no tiene validación completada')
            db.execute("UPDATE campaigns SET finalist=?,status='FROZEN' WHERE id=?",(finalist,cid))
            self.event(db,cid,'FINALIST_FROZEN',{'candidate':finalist,'reason':reason})

    def run(self, cid, candidate, phase, request_id):
        request_id=text(request_id,'Identificador de solicitud')
        if phase not in ('development','validation','final'): raise ValueError('Fase inválida')
        attempt_id=uuid.uuid4().hex
        try:
            with self.connection() as db:
                db.execute('BEGIN IMMEDIATE')
                row,m=self._get(db,cid)
                old=db.execute('SELECT * FROM attempts WHERE campaign=? AND request=?',(cid,request_id)).fetchone()
                if old:
                    if old['phase']!=phase or old['candidate']!=candidate: raise ValueError('Solicitud repetida con contenido distinto')
                    return self._attempt(old)
                item=next((i for i in m['candidates'] if i['id']==candidate),None)
                if item is None: raise ValueError('Candidata no registrada; no se amplía el presupuesto')
                if row['status']=='INSUFFICIENT': raise ValueError('Histórico insuficiente para el protocolo registrado')
                if m.get('gap_policy') is not None and phase=='final':raise ValueError('Evaluación final bloqueada por protocolo diagnóstico')
                if phase=='final':
                    if row['status']!='FROZEN' or row['finalist']!=candidate:
                        raise ValueError('Final bloqueado: finalista no fijada o acceso ya consumido')
                    if m['final_usage']!='declared_unused': raise ValueError('Muestra final reutilizada o sin procedencia de uso')
                    w=m['plan']['windows'][2]
                    overlap=db.execute('SELECT campaign FROM final_access WHERE instrument=? AND start<? AND end>?',
                                       (m['instrument'],w['end_exclusive'],w['start_time'])).fetchone()
                    if overlap: raise ValueError('Periodo final ya consumido por otra campaña de este instrumento')
                    db.execute('INSERT INTO final_access VALUES(?,?,?,?,?)',
                               (cid,m['instrument'],w['start_time'],w['end_exclusive'],attempt_id))
                    db.execute("UPDATE campaigns SET status='FINAL_CONSUMED' WHERE id=?",(cid,))
                    self.event(db,cid,'FINAL_ACCESS_CONSUMED',{'attempt':attempt_id,'candidate':candidate})
                else:
                    if row['status']!='RESEARCH': raise ValueError('Campaña congelada; no admite nuevos ensayos')
                    prior=db.execute('SELECT status FROM attempts WHERE campaign=? AND phase=? AND candidate=?',(cid,phase,candidate)).fetchone()
                    if prior: raise ValueError('Ensayo ya registrado; consultar su resultado, no repetirlo')
                    if phase=='validation':
                        prior=db.execute("SELECT status FROM attempts WHERE campaign=? AND phase='development' AND candidate=?",(cid,candidate)).fetchone()
                        if not prior or prior['status']!='COMPLETED': raise ValueError('Desarrollo no completado')
                db.execute('INSERT INTO attempts VALUES(?,?,?,?,?,?,?,?,?,?)',
                           (attempt_id,cid,request_id,phase,candidate,'RUNNING',now(),None,None,None))
                self.event(db,cid,'ATTEMPT_STARTED',{'attempt':attempt_id,'phase':phase,'candidate':candidate})
            # Commit the one-shot access BEFORE reading final prices for performance.
            try:
                data=json.loads(row['dataset'])
                if digest(data)!=m['data_hash']: raise ValueError('Datos de campaña alterados')
                if m.get('gap_policy') is not None:
                    from research_gap import simulate as gap_simulate
                    w=m['plan']['windows'][0 if phase=='development' else 1]
                    result=gap_simulate(data[:w['end']],item['strategy'],max(101,w['start']),w['end'],
                                        config=Config(**item['config']),partial_times=m['gap_policy']['partial_times'])
                elif phase=='development':
                    from temporal_validation import run_fold
                    result={'folds':[]}
                    for fold in m['plan']['folds']:
                        result['folds'].append(run_fold(data,[item],fold))
                else:
                    w=m['plan']['windows'][1 if phase=='validation' else 2]
                    result=simulate(data[:w['end']],item['strategy'],w['start'],w['end'],
                                    config=Config(**item['config']),liquidate=True)
                result_text=encode(result)
                state,error=('INCOMPLETE' if result.get('status')=='INCOMPLETE_OPEN_POSITION' else 'COMPLETED'),None
            except Exception as exc:
                state,error,result_text='FAILED',str(exc)[:1000],None
            with self.connection() as db:
                db.execute('UPDATE attempts SET status=?,ended=?,result=?,error=? WHERE id=?',
                           (state,now(),result_text,error,attempt_id))
                self.event(db,cid,'ATTEMPT_'+state,{'attempt':attempt_id,'error':error})
                return self._attempt(db.execute('SELECT * FROM attempts WHERE id=?',(attempt_id,)).fetchone())
        except ValueError as exc:
            with self.connection() as db: self.event(db,cid,'ACCESS_DENIED',{'phase':phase,'reason':str(exc)})
            raise

    @staticmethod
    def _attempt(row):
        result=dict(row)
        if result['result'] is not None: result['result']=json.loads(result['result'])
        return result

    def snapshot(self, cid=None):
        with self.connection() as db:
            rows=db.execute('SELECT id,created,title,manifest,manifest_hash,status,finalist FROM campaigns'+
                            (' WHERE id=?' if cid else '')+' ORDER BY created',(cid,) if cid else ()).fetchall()
            campaigns=[]
            for row in rows:
                c=dict(row);c['manifest']=json.loads(c['manifest'])
                c['attempts']=[self._attempt(a) for a in db.execute('SELECT * FROM attempts WHERE campaign=? ORDER BY started',(c['id'],))]
                c['events']=[dict(e) for e in db.execute('SELECT * FROM events WHERE campaign=? ORDER BY seq',(c['id'],))]
                campaigns.append(c)
            return {'version':'0.29','mode':'PAPER_ONLY','live_orders_enabled':False,'campaigns':campaigns,
                    'limitations':['Control dentro de esta base de datos; no impide abrir los originales por fuera.',
                                    'Uso previo declarado: no certifica independencia de la muestra.',
                                    'Final consumido incluso si falla o se interrumpe; no permite cambiar finalista.',
                                    'No aplica aún todos los criterios A-03 ni aprueba estrategias.']}


if __name__ == '__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Registro local de investigación; nunca envía órdenes')
    parser.add_argument('--db',type=Path,default=ROOT/'data/campaigns.db')
    commands=parser.add_subparsers(dest='command',required=True)
    create=commands.add_parser('create-current');create.add_argument('title')
    commands.add_parser('list')
    show=commands.add_parser('show');show.add_argument('campaign')
    run=commands.add_parser('run');run.add_argument('campaign');run.add_argument('candidate')
    run.add_argument('phase',choices=['development','validation','final']);run.add_argument('request_id')
    freeze=commands.add_parser('freeze');freeze.add_argument('campaign');freeze.add_argument('candidate');freeze.add_argument('reason')
    args=parser.parse_args();store=Campaigns(args.db)
    if args.command=='create-current':result=store.snapshot(store.create_current(args.title))
    elif args.command=='run':result=store.run(args.campaign,args.candidate,args.phase,args.request_id)
    elif args.command=='freeze':
        store.freeze(args.campaign,args.candidate,args.reason);result=store.snapshot(args.campaign)
    else:result=store.snapshot(getattr(args,'campaign',None))
    print(encode(result))
