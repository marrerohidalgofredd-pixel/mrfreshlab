"""Immutable historical evidence and auditable review states. Never places orders."""
import hashlib,json,math,sqlite3
from contextlib import closing
from datetime import datetime,timezone
from pathlib import Path
from research_lab import STRATEGIES

POLICY={'id':'exploratory-review-v1','minimum_trades':20,'max_drawdown_pct':10,'minimum_return_pct':0,
        'note':'Filtro exploratorio, no validación de rentabilidad futura. Aprobación manual solo para seguimiento PAPER.'}
RULES={'trend':'SMA20/SMA100 y cierre; largos/efectivo','breakout':'Ruptura de máximos de 20 velas; salida por mínimos de 10','reversion':'SMA20 y desviación estándar, reversión a la media','ensemble':'Mayoría de tendencia, ruptura y reversión'}
STATES={'CANDIDATA','EN_PRUEBAS','LISTA_REVISION','RECHAZADA','APROBADA_PAPER','PAUSADA','RETIRADA'}
def encoded(obj):return json.dumps(obj,sort_keys=True,ensure_ascii=False,allow_nan=False)
def digest(obj):return hashlib.sha256(encoded(obj).encode()).hexdigest()
def now():return datetime.now(timezone.utc).isoformat()

class Catalog:
    def __init__(self,path):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript('CREATE TABLE IF NOT EXISTS strategies(id TEXT PRIMARY KEY,payload TEXT); CREATE TABLE IF NOT EXISTS history(seq INTEGER PRIMARY KEY,strategy_id TEXT,at TEXT,state TEXT,reason TEXT); CREATE TABLE IF NOT EXISTS requests(id TEXT PRIMARY KEY,fingerprint TEXT,response TEXT);')
    def import_lab(self,lab,engine_hash):
        if lab.get('mode')!='PAPER_ONLY':raise ValueError('Solo evidencia PAPER')
        data_hash=lab.get('dataset',{}).get('sha256','')
        if len(data_hash)!=64 or len(engine_hash)!=64:raise ValueError('Faltan hashes de procedencia')
        candidates=[]
        for key,label in STRATEGIES.items():
            runs=[r for r in lab.get('runs',[]) if r.get('strategy')==key]
            if len(runs)!=4 or {(r.get('scenario'),r.get('window')) for r in runs}!={(s,w) for s in ('base','costes_altos') for w in ('desarrollo','evaluacion')}:raise ValueError('Evidencia incompleta o duplicada')
            for r in runs:
                for field in ('return_pct','max_drawdown_close_pct','fees','closed_trades','start_time','end_time'):
                    v=r.get(field)
                    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v):raise ValueError('Métrica inválida')
                if r['closed_trades']<0 or int(r['closed_trades'])!=r['closed_trades'] or r['start_time']>=r['end_time']:raise ValueError('Ventana inválida')
            evidence={'dataset':lab['dataset'],'config':lab['config'],'runs':[{k:v for k,v in r.items() if k not in ('equity','trades')} for r in runs],
                      'limitations':lab.get('limitations',[]),'engine_hash':engine_hash,'policy':POLICY,'rules':RULES[key]}
            identity=digest({'strategy':key,'evidence':evidence})
            candidates.append({'id':identity,'strategy':key,'name':label,'version':identity[:10],'state':'CANDIDATA','revision':0,'evidence':evidence,'review':None,'created_at':now(),'execution_linked':False})
        with closing(sqlite3.connect(self.path)) as db:
            db.execute('BEGIN IMMEDIATE')
            for item in candidates:
                inserted=db.execute('INSERT OR IGNORE INTO strategies VALUES(?,?)',(item['id'],encoded(item))).rowcount
                if inserted:db.execute('INSERT INTO history(strategy_id,at,state,reason) VALUES(?,?,?,?)',(item['id'],now(),'CANDIDATA','Evidencia histórica importada; no aprueba ejecución'))
            db.commit()
        return len(candidates)
    def act(self,identity,action,revision,reason,request_id):
        if not isinstance(request_id,str) or not 1<=len(request_id)<=100:raise ValueError('ID de petición requerido')
        if type(revision)is not int:raise ValueError('Revisión requerida')
        if not isinstance(reason,str) or not 3<=len(reason.strip())<=500:raise ValueError('Escribe un motivo de 3 a 500 caracteres')
        fingerprint=digest([identity,action,revision,reason])
        with closing(sqlite3.connect(self.path,timeout=20)) as db:
            try:
                db.execute('BEGIN IMMEDIATE');old=db.execute('SELECT fingerprint,response FROM requests WHERE id=?',(request_id,)).fetchone()
                if old:
                    if old[0]!=fingerprint:raise ValueError('ID reutilizado para otra acción')
                    return {**json.loads(old[1]),'replayed':True}
                row=db.execute('SELECT payload FROM strategies WHERE id=?',(identity,)).fetchone()
                if not row:raise ValueError('Estrategia desconocida')
                item=json.loads(row[0]);state=item['state']
                if item['revision']!=revision:raise ValueError('La ficha cambió; recarga antes de actuar')
                if action=='evaluate' and state in ('CANDIDATA','RECHAZADA','LISTA_REVISION'):
                    db.execute('INSERT INTO history(strategy_id,at,state,reason) VALUES(?,?,?,?)',(identity,now(),'EN_PRUEBAS','Evaluando evidencia guardada con '+POLICY['id']))
                    checks=[]
                    for r in item['evidence']['runs']:
                        if r['window']!='evaluacion':continue
                        checks.extend([{'scenario':r['scenario'],'metric':field,'value':r[field],'passed':passed} for field,passed in (
                            ('closed_trades',r['closed_trades']>=POLICY['minimum_trades']),('return_pct',r['return_pct']>POLICY['minimum_return_pct']),
                            ('max_drawdown_close_pct',r['max_drawdown_close_pct']<=POLICY['max_drawdown_pct']),('risk_blocked',r.get('risk_blocked') is False))])
                    checks.extend(item['evidence'].get('robustness',{}).get('checks',[]))
                    item['review']={'policy':POLICY,'at':now(),'checks':checks};state='LISTA_REVISION' if all(c['passed'] for c in checks) else 'RECHAZADA'
                elif action=='approve' and state=='LISTA_REVISION':state='APROBADA_PAPER'
                elif action=='pause' and state=='APROBADA_PAPER':state='PAUSADA'
                elif action=='resume' and state=='PAUSADA':state='APROBADA_PAPER'
                elif action=='retire' and state!='RETIRADA':state='RETIRADA'
                else:raise ValueError('Transición no permitida')
                item.update(state=state,revision=revision+1)
                db.execute('UPDATE strategies SET payload=? WHERE id=?',(encoded(item),identity))
                db.execute('INSERT INTO history(strategy_id,at,state,reason) VALUES(?,?,?,?)',(identity,now(),state,reason.strip()))
                result={'id':identity,'state':state,'revision':item['revision'],'execution_linked':False}
                db.execute('INSERT INTO requests VALUES(?,?,?)',(request_id,fingerprint,encoded(result)));db.commit();return result
            except Exception:db.rollback();raise
    def snapshot(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.execute('BEGIN')
            items=[json.loads(r[0]) for r in db.execute('SELECT payload FROM strategies ORDER BY rowid')]
            events=[dict(zip(('seq','strategy_id','at','state','reason'),r)) for r in db.execute('SELECT * FROM history ORDER BY seq DESC LIMIT 100')]
        return {'items':items,'events':events,'policy':POLICY,'mode':'PAPER_ONLY','live_orders_enabled':False,
                'note':'Catálogo de seguimiento. Aprobar una ficha no cambia la política del ciclo ni abre operaciones.'}
