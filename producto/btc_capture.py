"""Public BTCUSDT spot 1m observations, isolated from every execution ledger."""
import hashlib,json,sqlite3,time
from contextlib import closing
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from urllib.error import HTTPError, URLError

INSTRUMENT='BINANCE:SPOT:BTCUSDT:1m:UTC'
BASE='https://data-api.binance.vision'
STEP=60000

def public_get(route,params=None):
    if route not in ('time','klines','exchangeInfo'):raise ValueError('Read-only endpoint not allowed')
    with urlopen(BASE+'/api/v3/'+route+'?'+urlencode(params or {}),timeout=10) as response:
        return json.load(response)

class Capture:
    def __init__(self,path):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript('CREATE TABLE IF NOT EXISTS bars(t INTEGER PRIMARY KEY,payload TEXT NOT NULL,sha TEXT NOT NULL,received INTEGER NOT NULL); CREATE TABLE IF NOT EXISTS status(id INTEGER PRIMARY KEY CHECK(id=1),payload TEXT NOT NULL);')

    def _status(self,value):
        with closing(sqlite3.connect(self.path)) as db:
            db.execute('INSERT OR REPLACE INTO status VALUES(1,?)',(json.dumps(value),));db.commit()

    def snapshot(self,now=None):
        now=int(time.time()*1000) if now is None else now
        with closing(sqlite3.connect(self.path)) as db:
            row=db.execute('SELECT payload FROM status WHERE id=1').fetchone()
            count,last=db.execute('SELECT COUNT(*),MAX(t) FROM bars').fetchone()
        result=json.loads(row[0]) if row else {'status':'EMPTY'}
        age=now-result.get('received_at',now)
        if result['status']=='FRESH' and (age<0 or age>90000 or last is None or now-(last+STEP)>90000):result['status']='STALE'
        return {**result,'instrument':INSTRUMENT,'bars':count,'last_open_time':last,'mode':'OBSERVATION_ONLY','live_orders_enabled':False,'execution_eligible':False}

    def ingest(self,rows,server_time,received):
        if type(server_time)is not int or type(received)is not int or abs(received-server_time)>5000:raise ValueError('CLOCK_SKEW')
        if not isinstance(rows,list) or not rows:raise ValueError('EMPTY_RESPONSE')
        closed=[];previous=None
        for row in rows:
            if not isinstance(row,list) or len(row)!=12:raise ValueError('INVALID_KLINE')
            t,end=row[0],row[6]
            if type(t)is not int or type(end)is not int or t<0 or t%STEP or end!=t+STEP-1:raise ValueError('INVALID_TIME')
            if previous is not None and t!=previous+STEP:raise ValueError('GAP_OR_ORDER')
            previous=t
            if t>server_time:raise ValueError('FUTURE_BAR')
            values=[Decimal(str(row[i])) for i in (1,2,3,4,5)]
            if not all(v.is_finite() for v in values):raise ValueError('NON_FINITE')
            o,h,l,c,v=values
            if min(o,h,l,c)<=0 or v<0 or l>min(o,c) or h<max(o,c) or l>h:raise ValueError('INVALID_OHLC')
            if end>=server_time:continue
            payload=json.dumps({'instrument':INSTRUMENT,'open_time':t,'close_time':end,'open':str(o),'high':str(h),'low':str(l),'close':str(c),'volume':str(v)},sort_keys=True)
            closed.append((t,payload,hashlib.sha256(payload.encode()).hexdigest(),received))
        if not closed:raise ValueError('NO_CLOSED_BARS')
        with closing(sqlite3.connect(self.path)) as db:
            try:
                db.execute('BEGIN IMMEDIATE')
                last=db.execute('SELECT MAX(t) FROM bars').fetchone()[0]
                inserted=0
                for t,payload,sha,stamp in closed:
                    prior=db.execute('SELECT sha FROM bars WHERE t=?',(t,)).fetchone()
                    if prior:
                        if prior[0]!=sha:raise ValueError('CORRECTION_REQUIRES_REVIEW')
                        continue
                    if last is not None and t!=last+STEP:raise ValueError('GAP_OR_BACKWARD')
                    db.execute('INSERT INTO bars VALUES(?,?,?,?)',(t,payload,sha,stamp));inserted+=1;last=t
                status={'status':'FRESH' if server_time-(last+STEP)<=90000 else 'CATCHING_UP','received_at':received,'server_time':server_time,'inserted':inserted}
                db.execute('INSERT OR REPLACE INTO status VALUES(1,?)',(json.dumps(status),));db.commit()
            except BaseException:db.rollback();raise
        return self.snapshot(received)

    def poll(self,fetch=public_get,clock=lambda:int(time.time()*1000)):
        try:
            start=clock();remote=fetch('time')['serverTime'];end=clock()
            if end<start or end-start>5000 or abs(remote-(start+end)//2)>5000:raise ValueError('CLOCK_SKEW_OR_LATENCY')
            with closing(sqlite3.connect(self.path)) as db:last=db.execute('SELECT MAX(t) FROM bars').fetchone()[0]
            params={'symbol':'BTCUSDT','interval':'1m','limit':1000,'timeZone':'0'}
            if last is not None:params['startTime']=last
            rows=fetch('klines',params)
            return self.ingest(rows,remote,clock())
        except Exception as exc:
            retryable=isinstance(exc,(URLError,TimeoutError,ConnectionError))
            retry_after=0
            if isinstance(exc,HTTPError):
                retryable=exc.code==429 or 500<=exc.code<600
                try:retry_after=max(0,int(exc.headers.get('Retry-After','60')))
                except (TypeError,ValueError):retryable=False
            self._status({'status':'BLOCKED','received_at':clock(),'error':str(exc)[:250], 'retryable':retryable,'retry_after':retry_after})
            return self.snapshot(clock())

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description='One public read; no orders, keys, background loop or automatic retries')
    parser.add_argument('--status',action='store_true');args=parser.parse_args()
    capture=Capture(Path(__file__).resolve().parent/'data/current_btc/observations.db')
    if args.status:result=capture.snapshot()
    else:
        from operacion import InstanceLock
        with InstanceLock(capture.path.parent):result=capture.poll()
    print(json.dumps(result,ensure_ascii=False,indent=2))
