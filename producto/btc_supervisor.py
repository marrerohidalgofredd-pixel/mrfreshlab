"""Bounded public-data sessions with raw evidence; never an execution worker."""
import hashlib,json,time,threading
from pathlib import Path
from decimal import Decimal, InvalidOperation
from urllib.parse import urlencode
from urllib.request import urlopen
from btc_capture import Capture,BASE,INSTRUMENT
from operacion import InstanceLock

def write_json(path,value):
    temporary=path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    temporary.replace(path)

class ArchiveTransport:
    def __init__(self,directory):
        self.directory=Path(directory);self.directory.mkdir(parents=True,exist_ok=True)
    def __call__(self,route,params=None):
        if route not in ('time','klines','exchangeInfo'):raise ValueError('Public endpoint not allowed')
        url=BASE+'/api/v3/'+route+'?'+urlencode(params or {})
        with urlopen(url,timeout=10) as response:raw=response.read(2_000_001)
        if len(raw)>2_000_000:raise ValueError('Response too large')
        digest=hashlib.sha256(raw).hexdigest();target=self.directory/(digest+'.json')
        if not target.exists():
            if sum(p.stat().st_size for p in self.directory.glob('*.json'))+len(raw)>100_000_000:raise ValueError('Raw archive budget exhausted; review retention')
            with target.open('xb') as f:f.write(raw)
        elif hashlib.sha256(target.read_bytes()).hexdigest()!=digest:raise ValueError('Raw archive hash mismatch')
        with (self.directory/'receipts.jsonl').open('a',encoding='utf-8') as f:
            f.write(json.dumps({'url':url,'received_at':int(time.time()*1000),'sha256':digest})+'\n')
        return json.loads(raw)

def instrument(payload,received):
    if not isinstance(payload,dict):raise ValueError('Invalid instrument response')
    if type(received) is not int or received<0:raise ValueError('Invalid reception time')
    symbols=payload.get('symbols',[])
    if not isinstance(symbols,list) or len(symbols)!=1 or not isinstance(symbols[0],dict):raise ValueError('Expected exactly one instrument')
    symbol=symbols[0]
    if (symbol.get('symbol'),symbol.get('baseAsset'),symbol.get('quoteAsset'))!=('BTCUSDT','BTC','USDT'):raise ValueError('Wrong instrument')
    if symbol.get('status')!='TRADING' or symbol.get('isSpotTradingAllowed') is not True:raise ValueError('Spot instrument unavailable')
    source_filters=symbol.get('filters')
    if not isinstance(source_filters,list):raise ValueError('Invalid filters')
    filters={}
    for item in source_filters:
        if not isinstance(item,dict) or not isinstance(item.get('filterType'),str) or not item['filterType']:
            raise ValueError('Invalid filter type')
        name=item['filterType']
        if name in filters:raise ValueError('Duplicate filter type')
        filters[name]=item
    def numeric(name,key):
        raw=filters.get(name,{}).get(key)
        if isinstance(raw,bool) or not isinstance(raw,(str,int,float)) or len(str(raw))>100:
            raise ValueError('Missing or invalid filter')
        try:value=Decimal(str(raw))
        except InvalidOperation:raise ValueError('Missing or invalid filter') from None
        if not value.is_finite() or value<0:raise ValueError('Missing or invalid filter')
        return value
    required={'PRICE_FILTER':('minPrice','maxPrice','tickSize'),'LOT_SIZE':('minQty','maxQty','stepSize')}
    for name,keys in required.items():
        for key in keys:
            numeric(name,key)
        minimum,maximum=keys[:2]
        # Zero maxima can describe disabled rules; retain them, never infer eligibility.
        if numeric(name,maximum)!=0 and numeric(name,minimum)>numeric(name,maximum):
            raise ValueError('Contradictory filter bounds')
    if not ('MIN_NOTIONAL' in filters or 'NOTIONAL' in filters):raise ValueError('Missing notional filter')
    for name in ('MIN_NOTIONAL','NOTIONAL'):
        if name in filters:
            minimum=numeric(name,'minNotional')
            if 'maxNotional' in filters[name]:
                maximum=numeric(name,'maxNotional')
                if maximum!=0 and minimum>maximum:raise ValueError('Contradictory notional bounds')
    return {'instrument':INSTRUMENT,'provider':'Binance public spot','symbol':'BTCUSDT','base':'BTC','quote':'USDT','price_unit':'USDT/BTC','volume_unit':'BTC','bar_interval_ms':60000,'timezone':'UTC','received_at':received,'filters':filters,'fees':None,'account_eligibility':None,'execution_eligible':False,'scope':'Research metadata; not an account or order validation. Dynamic price filters and account fees remain unimplemented.'}

class DiagnosticError(RuntimeError):
    pass


class SessionDiagnostics:
    """Local session hook; failures stop supervision rather than silently skipping checks."""
    def __init__(self,directory,clock=lambda:int(time.time()*1000)):
        self.directory=Path(directory)
        self.output=self.directory.parent/'diagnostics/paper_readiness.json'
        self.clock=clock

    def __call__(self,report):
        from paper_readiness import assess,persist
        try:
            diagnosis=assess(self.directory,self.clock())
            result=persist(diagnosis,self.output)
            report['diagnostic']={k:result[k] for k in ('changed','paper_ready','blockers')}
            if result['changed']:
                write_json(self.output.parent/'last_change.json',diagnosis)
        except Exception as exc:
            report.update(state='STOPPED',reason='DIAGNOSTIC_ERROR',
                          diagnostic={'paper_ready':False,'error':'Local diagnostic failed'})
            write_json(self.directory/'session.json',report)
            raise DiagnosticError('Diagnostic failed; session stopped') from exc
        write_json(self.directory/'session.json',report)


def run_session(capture,fetch,*,cycles=120,interval=60,wait=None,clock=lambda:int(time.time()*1000),on_update=lambda s:None):
    if type(cycles)is not int or not 1<=cycles<=1440 or not 30<=interval<=300:raise ValueError('Bounded session requires 1..1440 cycles and 30..300 seconds')
    wait=wait or threading.Event().wait
    started=clock();failures=0;report={'attempts':0,'state':'RUNNING','started_at':started,'reason':'SESSION_COMPLETE','mode':'OBSERVATION_ONLY','live_orders_enabled':False}
    for i in range(cycles):
        if not 0<=clock()-started<86_400_000:
            report['reason']='SESSION_CLOCK_OR_MAX_DURATION';on_update(report);break
        result=capture.poll(fetch,clock);report.update(attempts=i+1,last=result)
        failed=result['status']=='BLOCKED';failures=failures+1 if failed else 0
        if failed and (not result.get('retryable') or failures>=3):
            report['reason']='STOPPED_ON_ERROR';on_update(report);break
        delay=max(interval*(2**failures),result.get('retry_after',0)) if failed else interval
        if delay>3600:report['reason']='RETRY_AFTER_REQUIRES_REVIEW';on_update(report);break
        on_update(report)
        if i+1<cycles and wait(delay):report['reason']='STOP_REQUESTED';break
    report.update(state='STOPPED',finished_at=clock())
    on_update(report)
    return report

def main():
    import argparse
    parser=argparse.ArgumentParser(description='Bounded observation session; default 120 polls, no orders')
    parser.add_argument('--cycles',type=int,default=120);parser.add_argument('--interval',type=int,default=60)
    args=parser.parse_args()
    if not 1<=args.cycles<=1440 or not 30<=args.interval<=300:parser.error('Cycles1..1440; interval30..300')
    directory=Path(__file__).resolve().parent/'data/current_btc';directory.mkdir(parents=True,exist_ok=True)
    with InstanceLock(directory):
        capture=Capture(directory/'observations.db');fetch=ArchiveTransport(directory/'raw')
        diagnose=SessionDiagnostics(directory)
        try:
            diagnose({'state':'STARTING','mode':'OBSERVATION_ONLY','live_orders_enabled':False})
            metadata=instrument(fetch('exchangeInfo',{'symbol':'BTCUSDT'}),int(time.time()*1000))
            write_json(directory/'instrument.json',metadata)
            report=run_session(capture,fetch,cycles=args.cycles,interval=args.interval,on_update=diagnose)
            print(json.dumps(report,ensure_ascii=False,indent=2))
        except KeyboardInterrupt:
            diagnose({'state':'STOPPED','reason':'STOP_REQUESTED','live_orders_enabled':False})
        except Exception as exc:
            capture._status({'status':'BLOCKED','received_at':int(time.time()*1000),'error':str(exc)[:250],'retryable':False})
            failure={'state':'STOPPED','reason':'DIAGNOSTIC_ERROR' if isinstance(exc,DiagnosticError) else 'SETUP_OR_STORAGE_ERROR','error':str(exc)[:250],'live_orders_enabled':False}
            if isinstance(exc,DiagnosticError):write_json(directory/'session.json',failure)
            else:diagnose(failure)
            raise

if __name__=='__main__':main()
