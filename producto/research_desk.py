"""Research intake, bounded PAPER screening, and an explicitly blocked live gate."""
import hashlib,json,sqlite3,threading,time
from contextlib import closing
from urllib.parse import urlparse
from strategy_catalog import encoded,digest,now
from research_lab import STRATEGIES

MARKETS=('crypto','indices_futures','stocks')
class ResearchDesk:
    def __init__(self,path,queue,robust,catalog):
        self.path=path;self.queue=queue;self.robust=robust;self.catalog=catalog;self.stop=threading.Event();self.thread=None
        with closing(sqlite3.connect(path)) as db:
            db.executescript('CREATE TABLE IF NOT EXISTS proposals(id TEXT PRIMARY KEY,payload TEXT); CREATE TABLE IF NOT EXISTS settings(id INTEGER PRIMARY KEY,auto INTEGER); INSERT OR IGNORE INTO settings VALUES(1,1);')
    def set_auto(self,enabled):
        if type(enabled)is not bool:raise ValueError('Estado inválido')
        with closing(sqlite3.connect(self.path)) as db:db.execute('UPDATE settings SET auto=?',(int(enabled),));db.commit()
        self.queue.control('start' if enabled else 'pause')
        return {'auto_paper':enabled}
    def submit(self,data):
        fields={k:data.get(k,'') for k in ('title','url','summary','market','symbol','template','kind')}
        if fields['market'] not in MARKETS:raise ValueError('Mercado inválido')
        if fields['kind'] not in ('strategy','code_idea','social'):raise ValueError('Tipo inválido')
        for key,minimum,maximum in [('title',4,160),('summary',15,3000),('url',8,1500),('symbol',1,30),('template',0,40)]:
            if not isinstance(fields[key],str) or not minimum<=len(fields[key].strip())<=maximum:raise ValueError('Campo inválido: '+key)
            fields[key]=fields[key].strip()
        url=urlparse(fields['url'])
        if url.scheme not in ('http','https') or not url.hostname or url.username or url.password:raise ValueError('Enlace público http/https requerido')
        if type(data.get('reviewed',False)) is not bool:raise ValueError('Revisión inválida')
        stop=data.get('stop_atr',2.)
        if isinstance(stop,bool) or stop not in (1.5,2,2.5):raise ValueError('Stop admitido: 1.5, 2 o 2.5 ATR')
        fields.update(stop_atr=float(stop),reviewed=data.get('reviewed',False))
        # Dedupe identical proposals without pretending different stops are new strategies.
        identity=digest(fields);item={**fields,'id':identity,'state':'INBOX','created_at':now(),'reason':'Pendiente de filtro','job_id':None,'catalog_id':None,'committee':None,'live_enabled':False}
        with closing(sqlite3.connect(self.path)) as db:db.execute('INSERT OR IGNORE INTO proposals VALUES(?,?)',(identity,encoded(item)));db.commit()
        with closing(sqlite3.connect(self.path)) as db:current=json.loads(db.execute('SELECT payload FROM proposals WHERE id=?',(identity,)).fetchone()[0])
        return {'id':identity,'state':current['state']}
    def _save(self,item):
        with closing(sqlite3.connect(self.path,timeout=30)) as db:db.execute('UPDATE proposals SET payload=? WHERE id=?',(encoded(item),item['id']));db.commit()
    def process_one(self):
        for item in self.snapshot()['proposals']:
            if item['state']=='INBOX':
                if not item['reviewed']:
                    item.update(state='NEEDS_REVIEW',reason='Falta revisar la fuente y traducir su idea a reglas concretas. No se considera visto un reel por su título.')
                elif item['kind']=='code_idea' or item['template'] not in STRATEGIES:
                    item.update(state='NEEDS_IMPLEMENTATION',reason='La idea necesita especificación, desarrollo y pruebas de código antes de simularse.')
                elif item['market']!='crypto' or item['symbol'].upper()!='BTCUSDT':
                    item.update(state='NEEDS_DATA',reason='No hay histórico validado para este mercado/símbolo. No se sustituye por BTC.')
                else:
                    config={'strategy':item['template'],'stop_atr':item['stop_atr'],'source_hash':self.queue.hash,'engine_hash':self.queue.engine,'sweep':'stops-v1'}
                    jobid=hashlib.sha256(encoded(config).encode()).hexdigest();job={'id':jobid,'config':config,'state':'QUEUED','attempts':0,'result':None,'error':None}
                    with closing(sqlite3.connect(self.queue.path,timeout=30)) as db:db.execute('INSERT OR IGNORE INTO jobs VALUES(?,?)',(jobid,encoded(job)));db.commit()
                    # Enqueue only. Existing pause/cancel controls remain authoritative.
                    item.update(state='PAPER_QUEUED',job_id=jobid,reason='Filtro superado: fuente revisada, plantilla ejecutable y datos disponibles. Prueba histórica PAPER, no paper en mercado actual.')
                    if self.snapshot()['auto_paper']:self.queue.control('start')
                self._save(item);return True
            if item['state']=='PAPER_QUEUED':
                job=next((j for j in self.queue.snapshot()['jobs'] if j['id']==item['job_id']),None)
                if not job:continue
                if job['state'] in ('FAILED','CANCELLED'):
                    item.update(state='PAPER_STOPPED',reason=job.get('error') or 'Trabajo cancelado');self._save(item);return True
                if job['state']!='COMPLETED':continue
                try:
                    report=self.robust.calculate(job['id']);promotion=self.robust.promote(job['id'],'Filtro de investigación: '+item['title'][:150]);cid=promotion['id']
                    card=next(c for c in self.catalog.snapshot()['items'] if c['id']==cid)
                    if card['state'] in ('CANDIDATA','LISTA_REVISION','RECHAZADA'):
                        self.catalog.act(cid,'evaluate',card['revision'],'Evaluación automática de investigación y robustez',digest(['research',item['id'],cid,card['revision']]))
                        card=next(c for c in self.catalog.snapshot()['items'] if c['id']==cid)
                    checks=card.get('review',{}).get('checks',[]) if card.get('review') else []
                    votes=[{'role':'Datos y método','pass':bool(report) and report['job_id']==job['id'],'reason':'Procedencia y protocolo registrados; histórico reutilizado.'},
                           {'role':'Riesgo','pass':bool(checks) and all(c['passed'] for c in checks if c['metric'] in ('max_drawdown_close_pct','risk_blocked')),'reason':'Límites y bloqueos de los escenarios calculados.'},
                           {'role':'Evidencia','pass':bool(checks) and all(c['passed'] for c in checks),'reason':'Todos los controles exploratorios, incluidas ventanas y costes adversos.'}]
                    passed=all(v['pass'] for v in votes) and card['state'] not in ('RETIRADA','PAUSADA')
                    item.update(state='COMMITTEE_REVIEW' if passed else 'REJECTED',catalog_id=cid,committee={'type':'RULE_BASED_NOT_INDEPENDENT_AI','votes':votes,'at':now(),'decision':'REQUIERE_REVISION_HUMANA' if passed else 'NO_SUPERA_FILTRO'},
                                reason='Supera controles exploratorios: pendiente de revisión humana y validación adicional; no se declara fiable para dinero real.' if passed else 'El comité de reglas ha rechazado la candidata; consulta los controles fallidos.')
                except Exception as exc:item.update(state='ERROR',reason=str(exc))
                self._save(item);return True
        return False
    def review(self,identity,decision,reason):
        if decision not in ('approve_research','reject') or not isinstance(reason,str) or not 5<=len(reason.strip())<=500:raise ValueError('Decisión o motivo inválido')
        with closing(sqlite3.connect(self.path)) as db:
            db.execute('BEGIN IMMEDIATE');row=db.execute('SELECT payload FROM proposals WHERE id=?',(identity,)).fetchone()
            if not row:raise ValueError('Propuesta desconocida')
            item=json.loads(row[0])
            if item['state']!='COMMITTEE_REVIEW':raise ValueError('Propuesta no disponible para revisión humana')
            item.update(state='REAL_AREA_BLOCKED' if decision=='approve_research' else 'REJECTED',human_review={'decision':decision,'reason':reason.strip(),'at':now()},reason='Expediente preparado; área real bloqueada hasta completar requisitos y autorización específica.' if decision=='approve_research' else reason.strip())
            db.execute('UPDATE proposals SET payload=? WHERE id=?',(encoded(item),identity));db.commit()
        return {'state':item['state'],'live_enabled':False}
    def snapshot(self):
        with closing(sqlite3.connect(self.path)) as db:
            items=[json.loads(r[0]) for r in db.execute('SELECT payload FROM proposals ORDER BY rowid DESC')];auto=bool(db.execute('SELECT auto FROM settings WHERE id=1').fetchone()[0])
        return {'proposals':items,'auto_paper':auto,'markets':MARKETS,'live_enabled':False,'committee':'Tres controles por reglas + revisión humana; no tres agentes IA independientes.',
                'real_gate':['Bróker y conciliación verificados','Capital, instrumentos y límites acordados','Validación fuera del histórico reutilizado y PAPER con datos actuales','Autorización explícita de activación real'],'social_access':'Búsqueda asistida de fuentes públicas; acceso a vídeos completo depende de disponibilidad y permisos. No API de IG/Facebook/TikTok conectada.'}
    def start(self):
        def loop():
            while not self.stop.wait(1):
                try:self.process_one()
                except sqlite3.OperationalError:pass
        self.thread=threading.Thread(target=loop,daemon=True);self.thread.start()
    def close(self):
        self.stop.set()
        if self.thread:self.thread.join()
