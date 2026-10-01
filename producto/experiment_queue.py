"""Bounded deterministic parameter sweep; atomic jobs, no orders or promotion."""
import hashlib,json,sqlite3,threading
from pathlib import Path
from contextlib import closing
from dataclasses import asdict
from research_lab import SOURCE,Config,STRATEGIES,validate,opinions,simulate

def dump(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,allow_nan=False)
class ExperimentQueue:
    def __init__(self,path,source=SOURCE):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        self.raw=Path(source).read_bytes();self.candles=validate(json.loads(self.raw));self.hash=hashlib.sha256(self.raw).hexdigest()
        self.engine=hashlib.sha256(Path(__file__).read_bytes()+Path(__file__).with_name('research_lab.py').read_bytes()).hexdigest()
        self.signals=None;self.stop_event=threading.Event();self.worker=None
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript('CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,payload TEXT); CREATE TABLE IF NOT EXISTS control(id INTEGER PRIMARY KEY,running INTEGER); INSERT OR IGNORE INTO control VALUES(1,0);')
    def create(self):
        added=0
        with closing(sqlite3.connect(self.path,timeout=30)) as db:
            db.execute('BEGIN IMMEDIATE')
            for key in STRATEGIES:
                for stop in (1.5,2.,2.5):
                    config={'strategy':key,'stop_atr':stop,'source_hash':self.hash,'engine_hash':self.engine,'sweep':'stops-v1'}
                    identity=hashlib.sha256(dump(config).encode()).hexdigest()
                    job={'id':identity,'config':config,'state':'QUEUED','attempts':0,'result':None,'error':None}
                    added+=db.execute('INSERT OR IGNORE INTO jobs VALUES(?,?)',(identity,dump(job))).rowcount
            db.commit()
        return {'added':added,'variants':12,'note':'Lote acotado: cuatro reglas × tres distancias de stop. No cambia las reglas de entrada.'}
    def control(self,action):
        if action not in ('start','pause','cancel'):raise ValueError('Acción inválida')
        with closing(sqlite3.connect(self.path,timeout=30)) as db:
            db.execute('BEGIN IMMEDIATE');db.execute('UPDATE control SET running=? WHERE id=1',(int(action=='start'),))
            if action=='cancel':
                for identity,payload in db.execute('SELECT * FROM jobs').fetchall():
                    job=json.loads(payload)
                    if job['state']=='QUEUED':job['state']='CANCELLED';db.execute('UPDATE jobs SET payload=? WHERE id=?',(dump(job),identity))
            db.commit()
        return {'action':action,'note':'El control se aplica entre variantes; una variante en cálculo termina antes.'}
    def run_one(self):
        # Keep computation in one write transaction: crashes roll back the whole
        # variant, multiple workers cannot claim the same job, readers use WAL.
        with closing(sqlite3.connect(self.path,timeout=30)) as db:
            db.execute('BEGIN IMMEDIATE')
            if not db.execute('SELECT running FROM control WHERE id=1').fetchone()[0]:return False
            pending=[json.loads(r[0]) for r in db.execute('SELECT payload FROM jobs ORDER BY rowid')]
            job=next((j for j in pending if j['state']=='QUEUED'),None)
            if not job:db.execute('UPDATE control SET running=0');db.commit();return False
            job['attempts']+=1
            try:
                if job['config']['source_hash']!=self.hash or job['config']['engine_hash']!=self.engine:raise ValueError('Fuente o motor cambiaron; crea un lote nuevo')
                if self.signals is None:self.signals=[opinions(self.candles,i) for i in range(len(self.candles))]
                split=200+int((len(self.candles)-200)*.7);runs=[]
                for scenario,slip in [('base',.0005),('costes_altos',.0015)]:
                    for window,start,end in [('desarrollo',200,split),('evaluacion',split,len(self.candles))]:
                        cfg=Config(stop_atr=job['config']['stop_atr'],slippage=slip)
                        result=simulate(self.candles,job['config']['strategy'],start,end,config=cfg,signals=self.signals)
                        result={k:v for k,v in result.items() if k not in ('equity','trades')};result.update(scenario=scenario,window=window,parameters=asdict(cfg));runs.append(result)
                job.update(state='COMPLETED',result={'runs':runs,'source_hash':self.hash,'engine_hash':self.engine,'note':'Exploración de parámetros sobre histórico ya utilizado. No holdout virgen ni aprobación automática.'})
            except Exception as exc:job.update(state='FAILED',error=str(exc))
            db.execute('UPDATE jobs SET payload=? WHERE id=?',(dump(job),job['id']));db.commit();return True
    def snapshot(self):
        with closing(sqlite3.connect(self.path,timeout=30)) as db:
            db.execute('BEGIN');running=bool(db.execute('SELECT running FROM control WHERE id=1').fetchone()[0]);jobs=[json.loads(r[0]) for r in db.execute('SELECT payload FROM jobs ORDER BY rowid')]
        return {'running':running,'jobs':jobs,'completed':sum(j['state']=='COMPLETED' for j in jobs),'total':len(jobs),'mode':'PAPER_ONLY','orders_enabled':False}
    def start_worker(self):
        with closing(sqlite3.connect(self.path)) as db:db.execute('PRAGMA journal_mode=WAL')
        self.control('pause')
        def loop():
            while not self.stop_event.wait(.4):
                try:self.run_one()
                except sqlite3.OperationalError:pass
        self.worker=threading.Thread(target=loop,daemon=True);self.worker.start()
    def close(self):
        self.stop_event.set()
        if self.worker:self.worker.join()
