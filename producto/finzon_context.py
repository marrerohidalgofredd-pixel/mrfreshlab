"""External read-only observations. Never an execution or historical price source."""
from __future__ import annotations
import hashlib, json, queue, shutil, subprocess, threading, time
from datetime import datetime, timezone
from pathlib import Path

PUBLIC_TOOLS = ('finzon_search_markets', 'finzon_get_market_snapshot', 'finzon_get_market_news')
REQUESTS = (
    ('btc_catalog', 'finzon_search_markets', {'query':'BTC','limit':5}),
    ('gold_catalog', 'finzon_search_markets', {'query':'oro','limit':5}),
    ('nasdaq_catalog', 'finzon_search_markets', {'query':'Nasdaq','limit':5}),
    ('sp500_catalog', 'finzon_search_markets', {'query':'S&P 500','limit':5}),
    ('btc_snapshot', 'finzon_get_market_snapshot', {'market':'BTC'}),
    ('news', 'finzon_get_market_news', {'query':'Bitcoin gold Nasdaq S&P 500','language':'es'}),
)
ENDPOINT='https://finzon.ai/api/mcp/finzon'
def now():return datetime.now(timezone.utc).isoformat()
def encode(value):return json.dumps(value,ensure_ascii=False,allow_nan=False,separators=(',',':'))

class CodexReadClient:
    """Official credential handling; ephemeral RPC session, no AI turn or tokens copied."""
    def __init__(self):self.process=None;self.inbox=queue.Queue();self.seq=0
    def __enter__(self):
        binary=shutil.which('codex')
        if not binary:raise RuntimeError('Codex CLI no disponible. Abre Codex y comprueba su instalación.')
        args=[binary,'-c',f'mcp_servers.finzon.url={json.dumps(ENDPOINT)}','-c',f'mcp_servers.finzon.enabled_tools={json.dumps(PUBLIC_TOOLS)}','app-server']
        self.process=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,encoding='utf-8',creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        def read():
            for line in self.process.stdout:
                try:self.inbox.put(json.loads(line))
                except ValueError:pass
            self.inbox.put({'closed':True})
        threading.Thread(target=read,daemon=True).start()
        try:
            self.rpc('initialize',{'clientInfo':{'name':'mrfresh_readonly_context','version':'0.31'},'capabilities':{'experimentalApi':True}})
            self.thread=self.rpc('thread/start',{'ephemeral':True,'cwd':str(Path(__file__).resolve().parent),'approvalPolicy':'never'})['thread']['id']
            return self
        except BaseException:
            self.__exit__();raise
    def rpc(self,method,params):
        self.seq+=1;identity=self.seq
        self.process.stdin.write(encode({'id':identity,'method':method,'params':params})+'\n');self.process.stdin.flush()
        deadline=time.monotonic()+55
        while True:
            wait=deadline-time.monotonic()
            if wait<=0:raise TimeoutError('FinZon no respondió dentro del plazo.')
            try:item=self.inbox.get(timeout=wait)
            except queue.Empty:raise TimeoutError('FinZon no respondió dentro del plazo.') from None
            if item.get('closed'):raise RuntimeError('El cliente Codex se cerró antes de responder.')
            if item.get('id')==identity:
                if 'error' in item:raise RuntimeError('No se pudo completar la consulta de lectura de FinZon.')
                return item['result']
            if 'id' in item and 'method' in item:
                self.process.stdin.write(encode({'id':item['id'],'error':{'code':-32601,'message':'Interactive requests are not supported by this read-only collector'}})+'\n');self.process.stdin.flush()
    def call(self,tool,arguments):
        if tool not in PUBLIC_TOOLS:raise ValueError('Herramienta fuera del permiso de lectura pública')
        return self.rpc('mcpServer/tool/call',{'threadId':self.thread,'server':'finzon','tool':tool,'arguments':arguments})
    def __exit__(self,*_):
        if self.process:
            self.process.terminate()
            try:self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:self.process.kill();self.process.wait(timeout=5)
            for stream in (self.process.stdin,self.process.stdout):
                if stream:stream.close()

def observation(tool,arguments,response,received_at=None):
    if tool not in PUBLIC_TOOLS:raise ValueError('Herramienta no permitida')
    if not isinstance(response,dict):raise ValueError('Respuesta inválida')
    data=response.get('structuredContent')
    if data is None:
        blocks=[b.get('text','') for b in response.get('content',[]) if b.get('type')=='text']
        if len(blocks)!=1:raise ValueError('Respuesta sin contenido estructurado reconocido')
        data=json.loads(blocks[0])
    if isinstance(data,dict) and data.get('error')=='PLAN_REQUIRED':raise ValueError('PLAN_REQUIRED: límite de consultas de FinZon alcanzado. No se ha activado ningún plan ni realizado depósitos.')
    if response.get('isError') or not isinstance(data,dict) or not data or data.get('error') or data.get('success') is False:raise ValueError('Respuesta sin datos válidos')
    raw=encode(data)
    if len(raw.encode())>1_000_000:raise ValueError('Respuesta demasiado grande')
    # Preserve provider fields; never infer a source timestamp from our receipt time.
    received=received_at or now()
    quality=[]
    if tool=='finzon_get_market_snapshot':
        for candle in data.get('candles',[]):
            if not isinstance(candle,dict) or not isinstance(candle.get('t'),(int,float)) or not isinstance(candle.get('T'),(int,float)):
                quality.append('CANDLE_TIME_INVALID');break
            if candle['t']>datetime.fromisoformat(received).timestamp()*1000+60000:
                quality.append('FUTURE_CANDLE_OPEN');break
        quality.append('SNAPSHOT_TIME_NOT_PROVIDED_OR_NOT_NORMALIZED')
    return {'provider':'FinZon','endpoint':ENDPOINT,'tool':tool,'arguments':arguments,'received_at':received,'source_time':None,'source_time_status':'NOT_NORMALIZED','quality_flags':quality,'source_hash':hashlib.sha256(raw.encode()).hexdigest(),'payload':data,'use':'EXTERNAL_CONTEXT_ONLY','live_orders_enabled':False}

class FinzonContext:
    def __init__(self,path,client_factory=CodexReadClient):
        self.path=Path(path);self.client_factory=client_factory;self.lock=threading.Lock();self.running=False;self.last_attempt=0.;self.worker=None
    def load(self):
        if not self.path.exists():return {'status':'NOT_COLLECTED','records':{},'errors':[]}
        try:return json.loads(self.path.read_text(encoding='utf-8'))
        except (ValueError,OSError):return {'status':'INVALID_CACHE','records':{},'errors':['No se pudo leer la caché local.']}
    def snapshot(self):
        with self.lock:
            data=self.load();data['running']=self.running
        for record in data.get('records',{}).values():
            try:age=(datetime.now(timezone.utc)-datetime.fromisoformat(record['received_at'])).total_seconds()
            except (ValueError,KeyError,TypeError):age=-1
            record['receipt_age_seconds']=round(age,1)
            record['cache_state']='RECENT_RECEIPT_SOURCE_TIME_UNVERIFIED' if 0<=age<=300 else 'STALE_OR_INVALID'
        data.update(mode='EXTERNAL_CONTEXT_ONLY',live_orders_enabled=False,refresh='MANUAL',note='Contexto externo. No alimenta órdenes, históricos ni aprobación del comité. Hora de origen no normalizada: una consulta reciente no garantiza un precio vigente.')
        return data
    def start(self):
        with self.lock:
            if self.running:return {'status':'BUSY'}
            if time.monotonic()-self.last_attempt<60:return {'status':'COOLDOWN','retry_after_seconds':60}
            self.running=True;self.last_attempt=time.monotonic()
        self.worker=threading.Thread(target=self.collect,daemon=True);self.worker.start()
        return {'status':'STARTED'}
    def collect(self):
        with self.lock:data=self.load()
        data['errors']=[];data['attempted_at']=now();completed=0
        try:
            with self.client_factory() as client:
                for key,tool,args in REQUESTS:
                    data['records'][key]=observation(tool,args,client.call(tool,args));completed+=1
            data['status']='COLLECTED'
        except Exception as error:
            # Fail closed; no funding prompts, automatic OAuth or tool substitutions.
            data['status']='PARTIAL' if completed else 'FAILED'
            data['errors']=[str(error)[:250] if isinstance(error,(ValueError,TimeoutError,RuntimeError)) else 'Fallo de comunicación con FinZon.']
        finally:
            try:
                self.path.parent.mkdir(parents=True,exist_ok=True)
                temporary=self.path.with_suffix('.partial');temporary.write_text(encode(data),encoding='utf-8');temporary.replace(self.path)
            finally:
                with self.lock:self.running=False
    def close(self):
        if self.worker:self.worker.join(timeout=1)

if __name__=='__main__':
    context=FinzonContext(Path(__file__).resolve().parent/'data/finzon/context.json')
    context.collect()
    result=context.snapshot()
    print(encode({'status':result['status'],'records':list(result.get('records',{})),'errors':result['errors']}))
