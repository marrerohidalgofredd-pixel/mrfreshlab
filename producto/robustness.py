"""Reproducible exploratory checks. No real orders, no untouched holdout claim."""
import hashlib,json,random,sqlite3
from contextlib import closing
from datetime import datetime,timezone
from research_lab import Config,simulate,opinions,HOUR,STRATEGIES
from strategy_catalog import digest,encoded,now,RULES,POLICY
from pathlib import Path

PROTOCOL='robustness-exploratory-v1'
def bootstrap(pnls,seed,draws=200):
    if not pnls:return {'status':'INSUFFICIENT','trades':0,'draws':0}
    rng=random.Random(seed);returns=[];drawdowns=[]
    for _ in range(draws):
        equity=peak=10000.;dd=0.
        for _ in pnls:
            equity+=rng.choice(pnls);peak=max(peak,equity);dd=max(dd,100*(1-equity/peak))
        returns.append((equity/10000-1)*100);drawdowns.append(dd)
    returns.sort();drawdowns.sort()
    return {'status':'COMPUTED','trades':len(pnls),'draws':draws,'seed':seed,'return_p05_pct':returns[int(.05*(draws-1))],'drawdown_p95_pct':drawdowns[int(.95*(draws-1))],
            'note':'Remuestreo independiente con reemplazo de PnL neto fijo; saldo inicial 10000. No reproduce dependencia temporal, precios, capitalización ni nuevos fills. Diagnóstico, no probabilidad de éxito.'}

class Robustness:
    def __init__(self,queue,catalog):
        self.queue=queue;self.catalog=catalog;self.protocol_hash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        with closing(sqlite3.connect(queue.path)) as db:db.execute('CREATE TABLE IF NOT EXISTS robustness(id TEXT PRIMARY KEY,payload TEXT)')
    def job(self,identity):
        job=next((j for j in self.queue.snapshot()['jobs'] if j['id']==identity),None)
        if not job or job['state']!='COMPLETED':raise ValueError('Primero calcula la variante')
        if job['config']['source_hash']!=self.queue.hash or job['config']['engine_hash']!=self.queue.engine:raise ValueError('Cambió la fuente o el motor; recalcula el experimento')
        return job
    def calculate(self,identity):
        job=self.job(identity);key=digest([identity,self.protocol_hash])
        with closing(sqlite3.connect(self.queue.path)) as db:
            old=db.execute('SELECT payload FROM robustness WHERE id=?',(key,)).fetchone()
            if old:return json.loads(old[0])
        q=self.queue;n=len(q.candles);start=200+int((n-200)*.7);edges=[start+(n-start)*i//3 for i in range(4)]
        if min(b-a for a,b in zip(edges,edges[1:]))<20:raise ValueError('Faltan velas para tres ventanas de al menos 20 horas')
        signals=q.signals or [opinions(q.candles,i) for i in range(n)];runs=[]
        for i,(a,b) in enumerate(zip(edges,edges[1:])):
            r=simulate(q.candles,job['config']['strategy'],a,b,config=Config(stop_atr=job['config']['stop_atr']),signals=signals)
            runs.append({k:v for k,v in r.items() if k not in ('trades','equity')})
        stress=simulate(q.candles,job['config']['strategy'],start,n,config=Config(stop_atr=job['config']['stop_atr'],fee=.002,slippage=.0025),signals=signals)
        base=simulate(q.candles,job['config']['strategy'],start,n,config=Config(stop_atr=job['config']['stop_atr']),signals=signals)
        checks=[{'scenario':'Tres ventanas','metric':'positive_windows','value':sum(r['return_pct']>0 for r in runs),'passed':sum(r['return_pct']>0 for r in runs)>=2},
                {'scenario':'Tres ventanas','metric':'minimum_window_trades','value':min(r['closed_trades'] for r in runs),'passed':min(r['closed_trades'] for r in runs)>=5},
                {'scenario':'Tres ventanas','metric':'max_drawdown_close_pct','value':max(r['max_drawdown_close_pct'] for r in runs),'passed':all(r['max_drawdown_close_pct']<=10 and not r['risk_blocked'] for r in runs)},
                {'scenario':'Costes adversos','metric':'return_pct','value':stress['return_pct'],'passed':stress['return_pct']>0 and not stress['risk_blocked']}]
        report={'id':key,'job_id':identity,'protocol':PROTOCOL,'protocol_hash':self.protocol_hash,'checks':checks,'windows':runs,
                'stress':{k:v for k,v in stress.items() if k not in ('trades','equity')},'stress_config':{'fee':.002,'slippage':.0025},
                'bootstrap':bootstrap([t['pnl'] for t in base['trades']],int(identity[:8],16)),
                'note':'Umbrales exploratorios: 2/3 ventanas positivas, ≥5 cierres por ventana, caída ≤10% sin bloqueo y retorno positivo bajo costes adversos. Sin optimización por ventana ni walk-forward. Histórico reutilizado. Monte Carlo no decide aprobación.'}
        with closing(sqlite3.connect(q.path)) as db:db.execute('INSERT OR IGNORE INTO robustness VALUES(?,?)',(key,encoded(report)));db.commit()
        return report
    def promote(self,identity,reason):
        if not isinstance(reason,str) or not 3<=len(reason.strip())<=500:raise ValueError('Escribe un motivo de revisión de 3 a 500 caracteres')
        job=self.job(identity);key=digest([identity,self.protocol_hash])
        with closing(sqlite3.connect(self.queue.path)) as db:row=db.execute('SELECT payload FROM robustness WHERE id=?',(key,)).fetchone()
        if not row:raise ValueError('Calcula y revisa la robustez antes de incorporar')
        report=json.loads(row[0]);q=self.queue
        def iso(ms):return datetime.fromtimestamp(ms/1000,timezone.utc).isoformat()
        evidence={'dataset':{'sha256':q.hash,'source_label':'Histórico BTC recuperado; proveedor no contrastado de nuevo','symbol':'BTCUSDT','timeframe':'1h','start':iso(q.candles[0]['time']),'end_exclusive':iso(q.candles[-1]['time']+HOUR)},
            'config':job['result']['runs'][0]['parameters'],'runs':job['result']['runs'],'engine_hash':q.engine,'policy':POLICY,'rules':RULES[job['config']['strategy']],
            'robustness':report,'job_id':identity,'limitations':[report['note'],report['bootstrap'].get('note','Monte Carlo: sin operaciones suficientes.'),'La incorporación crea una candidata; no aprueba ni abre operaciones.']}
        cid=digest({'strategy':job['config']['strategy'],'evidence':evidence});item={'id':cid,'strategy':job['config']['strategy'],'name':STRATEGIES[job['config']['strategy']]+' · stop '+str(job['config']['stop_atr'])+' ATR','version':cid[:10],'state':'CANDIDATA','revision':0,'evidence':evidence,'review':None,'created_at':now(),'execution_linked':False}
        with closing(sqlite3.connect(self.catalog.path)) as db:
            db.execute('BEGIN IMMEDIATE');added=db.execute('INSERT OR IGNORE INTO strategies VALUES(?,?)',(cid,encoded(item))).rowcount
            if added:db.execute('INSERT INTO history(strategy_id,at,state,reason) VALUES(?,?,?,?)',(cid,now(),'CANDIDATA','Incorporación revisada: '+reason.strip()))
            actual=json.loads(db.execute('SELECT payload FROM strategies WHERE id=?',(cid,)).fetchone()[0])['state'];db.commit()
        return {'id':cid,'added':bool(added),'state':actual,'note':'Ficha incorporada para evaluación. No se abre ninguna operación.'}
    def snapshot(self):
        with closing(sqlite3.connect(self.queue.path)) as db:
            reports=[json.loads(r[0]) for r in db.execute('SELECT payload FROM robustness')]
        return [r for r in reports if r['protocol_hash']==self.protocol_hash]
