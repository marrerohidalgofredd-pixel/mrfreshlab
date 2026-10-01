"""Auditable historical PAPER replay. Fixed experimental technical rules, no live orders.

Five correlated rules on one OHLCV series are NOT five independent AI agents.
All entry decisions use the previous closed candle; simulated fills use the next.
"""
from contextlib import closing
from datetime import datetime,timezone
from pathlib import Path
from statistics import mean
import hashlib,json,math,sqlite3
from decision_council import decide
from research_lab import validate,HOUR

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'core_v09/resultados_v05/velas_BTCUSDT_1h_363d_hasta_2026-08-30.json'
POLICY='technical-paper-v1'
FEE=.001
SLIP=.0005

def stamp(ms):return datetime.fromtimestamp(ms/1000,timezone.utc).isoformat()

def analyze(candles,index):
    if index<100:raise ValueError('Faltan velas de calentamiento')
    bars=candles[index-100:index+1];closes=[c['close'] for c in bars];last=closes[-1]
    fast,slow=mean(closes[-20:]),mean(closes[-100:])
    atr=mean(max(b['high']-b['low'],abs(b['high']-a['close']),abs(b['low']-a['close'])) for a,b in zip(bars[-15:-1],bars[-14:]))
    high=max(b['high'] for b in bars[-21:-1]);low=min(b['low'] for b in bars[-21:-1]);momentum=last/closes[-11]-1
    volume_ratio=bars[-1]['volume']/mean(b['volume'] for b in bars[-21:-1]) if mean(b['volume'] for b in bars[-21:-1])>0 else 0
    rules={
      'trend_fast':('LONG' if last>fast else 'SHORT',f'Cierre {last:.2f} / SMA20 {fast:.2f}'),
      'trend_slow':('LONG' if fast>slow else 'SHORT',f'SMA20 {fast:.2f} / SMA100 {slow:.2f}'),
      'breakout':('LONG' if last>high else 'SHORT' if last<low else 'HOLD',f'Rango previo 20 velas: {low:.2f}–{high:.2f}'),
      'momentum':('LONG' if momentum>.002 else 'SHORT' if momentum<-.002 else 'HOLD',f'Retorno 10 velas {momentum:.4%}'),
      'volume_confirmation':(('LONG' if last>closes[-2] else 'SHORT') if volume_ratio>1.1 else 'HOLD',f'Volumen relativo {volume_ratio:.3f}')}
    reports={k:{'status':'ok','signal':signal,'confidence':1.,'reason':reason,'symbol':'BTCUSDT','as_of':stamp(candles[index]['time']+HOUR),'policy':POLICY} for k,(signal,reason) in rules.items()}
    return {'reports':reports,'atr':atr,'close':last,'as_of':stamp(candles[index]['time']+HOUR),'index':index,'source':'HISTORICAL_REPLAY',
            'note':'Cinco reglas técnicas correlacionadas; confidence=1 es peso de voto, no probabilidad de acierto.'}

class PaperCycle:
    def __init__(self,path,source=SOURCE):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        raw=Path(source).read_bytes();self.candles=validate(json.loads(raw));self.source_hash=hashlib.sha256(raw).hexdigest()
        if len(self.candles)<203:raise ValueError('Histórico demasiado corto')
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript('CREATE TABLE IF NOT EXISTS cycle(id INTEGER PRIMARY KEY,payload TEXT NOT NULL); CREATE TABLE IF NOT EXISTS requests(id TEXT PRIMARY KEY,n INTEGER,result TEXT); CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY,bar INTEGER,kind TEXT,payload TEXT); CREATE TABLE IF NOT EXISTS experience(id TEXT PRIMARY KEY,payload TEXT);')
            row=db.execute('SELECT payload FROM cycle WHERE id=1').fetchone()
            if row:
                s=json.loads(row[0])
                if s['source_hash']!=self.source_hash or s['policy']!=POLICY:raise ValueError('El histórico o política cambió: conserva la sesión y usa una base nueva')
            else:
                s={'source_hash':self.source_hash,'policy':POLICY,'cursor':200,'cash':10000.,'equity':10000.,'peak':10000.,'drawdown_pct':0.,'day':None,'day_start':10000.,'position':None,'last_analysis':None,'last_decision':None,'last_risk':None,'last_trade':None,'closed_trades':0,'net_pnl':0.,'fees':0.,'kill_switch':False,'finished':False}
                db.execute('INSERT INTO cycle VALUES(1,?)',(json.dumps(s),))
            db.commit()

    def _event(self,db,index,kind,payload):
        db.execute('INSERT INTO events(bar,kind,payload) VALUES(?,?,?)',(index,kind,json.dumps(payload,allow_nan=False)))

    def _close(self,db,s,i,price,reason):
        p=s['position'];fill=price*(1-SLIP);fee=fill*p['quantity']*FEE;net=fill*p['quantity']-fee
        pnl=net-p['cost'];s['cash']+=net;s['fees']+=fee;s['net_pnl']+=pnl;s['closed_trades']+=1
        trade={**p,'exit_time':stamp(self.candles[i]['time']+(HOUR if reason=='end_of_data' else 0)),
               'exit_bar_index':i,'exit_price':fill,'exit_fee':fee,'net_pnl':pnl,'reason':reason,
               'timing_note':'Hora exacta intravela desconocida para stop; timestamp identifica la vela.',
               'source':'HISTORICAL_REPLAY','mode':'PAPER_ONLY','rule_outcomes':{k:{'signal':v['signal'],'trade_net_pnl':pnl,'causal_claim':False} for k,v in p['reports'].items() if k!='riesgo'}}
        db.execute('INSERT INTO experience VALUES(?,?)',(p['id'],json.dumps(trade,allow_nan=False)))
        s['last_trade']=trade;s['position']=None
        self._event(db,i,'PAPER_CLOSED',{'trade_id':p['id'],'pnl':pnl,'reason':reason})
        self._event(db,i,'EXPERIENCE_SAVED',{'trade_id':p['id'],'rules_evaluated':5,'note':'Resultado observado; no actualización automática de estrategia ni hecho aprobado en memoria colectiva'})

    def _step(self,db,s):
        i=s['cursor'];bar=self.candles[i];analysis=analyze(self.candles,i-1)
        day=stamp(bar['time'])[:10]
        if s['day']!=day:s['day']=day;s['day_start']=s['equity']
        self._event(db,i,'DATA_VALIDATED',{'signal_candle':i-1,'as_of':analysis['as_of'],'source_hash':self.source_hash})
        self._event(db,i,'ANALYSIS_READY',{'rules':5,'atr':analysis['atr'],'policy':POLICY})
        available=min(s['equity']*.005, max(0,s['equity']-s['day_start']+200),max(0,s['equity']-9000))
        risk_ok=not s['kill_switch'] and available>1 and analysis['atr']>0
        reports=analysis['reports'];reports['riesgo']={'status':'ok','allow_trade':risk_ok,'risk_veto':not risk_ok,'max_risk_pct':.5,'reason':'Presupuesto PAPER: 0.5%, pérdida diaria 200, suelo 9000; no reglas de firma','as_of':analysis['as_of']}
        decision=decide(reports).to_dict();s['last_analysis']=analysis;s['last_decision']=decision
        s['last_risk']={'allow_trade':risk_ok,'budget':available,'kill_switch':s['kill_switch'],'max_risk_pct':.5}
        self._event(db,i,'COUNCIL_DECIDED',{'decision':decision['decision'],'quorum':decision['quorum'],'input_hash':decision['input_hash']})
        self._event(db,i,'RISK_CHECKED',s['last_risk'])
        closed=False
        if s['position']:
            p=s['position']
            if bar['open']<=p['stop']:self._close(db,s,i,bar['open'],'gap_stop');closed=True
            elif s['kill_switch'] or not risk_ok or decision['decision']=='SHORT' or i-p['entry_bar_index']>=72:
                self._close(db,s,i,bar['open'],'kill_switch' if s['kill_switch'] else 'risk' if not risk_ok else 'signal' if decision['decision']=='SHORT' else 'time_limit');closed=True
        if not s['position'] and not closed and decision['decision']=='LONG' and risk_ok:
            fill=bar['open']*(1+SLIP);distance=analysis['atr']*2;stop=fill-distance
            if stop>0:
                loss_unit=fill*(1+FEE)-stop*(1-SLIP)*(1-FEE)
                quantity=math.floor(min(s['cash']*.25/(fill*(1+FEE)),available/loss_unit)*1000)/1000
                if quantity>=.001:
                    cost=quantity*fill*(1+FEE);fee=quantity*fill*FEE
                    trade_id=hashlib.sha256(f'{self.source_hash}:{POLICY}:{i}'.encode()).hexdigest()
                    self._event(db,i,'TRADE_INTENT',{'trade_id':trade_id,'side':'LONG','quantity':quantity,'risk':quantity*loss_unit})
                    s['position']={'id':trade_id,'entry_bar_index':i,'signal_bar_index':i-1,'entry_time':stamp(bar['time']),'entry_price':fill,'quantity':quantity,'stop':stop,'entry_fee':fee,'cost':cost,'reports':reports,'council':decision,'policy':POLICY,'source_hash':self.source_hash}
                    s['cash']-=cost;s['fees']+=fee;self._event(db,i,'PAPER_OPENED',{'trade_id':trade_id,'fill':fill,'quantity':quantity,'stop':stop,'live_order':False})
                else:self._event(db,i,'NO_TRADE',{'reason':'Tamaño mínimo no disponible'})
        elif not s['position']:self._event(db,i,'NO_TRADE',{'reason':decision['decision'] if not closed else 'Cierre realizado en esta vela'})
        if s['position'] and bar['low']<=s['position']['stop']:self._close(db,s,i,s['position']['stop'],'stop')
        if i==len(self.candles)-1 and s['position']:self._close(db,s,i,bar['close'],'end_of_data')
        s['equity']=s['cash']+(s['position']['quantity']*bar['close'] if s['position'] else 0)
        s['peak']=max(s['peak'],s['equity']);s['drawdown_pct']=max(s['drawdown_pct'],100*(1-s['equity']/s['peak']))
        s['cursor']+=1;s['finished']=s['cursor']>=len(self.candles)

    def advance(self,n,request_id):
        if type(n)is not int or not 1<=n<=168:raise ValueError('Avance permitido: 1–168 velas')
        if not isinstance(request_id,str) or not 1<=len(request_id)<=100:raise ValueError('ID de petición requerido')
        with closing(sqlite3.connect(self.path,timeout=20)) as db:
            try:
                db.execute('BEGIN IMMEDIATE');previous=db.execute('SELECT n,result FROM requests WHERE id=?',(request_id,)).fetchone()
                if previous:
                    if previous[0]!=n:raise ValueError('ID reutilizado con otra cantidad')
                    return {**json.loads(previous[1]),'replayed':True}
                s=json.loads(db.execute('SELECT payload FROM cycle WHERE id=1').fetchone()[0]);start=s['cursor']
                for _ in range(n):
                    if s['finished']:break
                    self._step(db,s)
                db.execute('UPDATE cycle SET payload=? WHERE id=1',(json.dumps(s,allow_nan=False),))
                result={'status':'FINISHED' if s['finished'] else 'ADVANCED','steps':s['cursor']-start,'cursor':s['cursor'],'closed_trades':s['closed_trades'],'equity':s['equity'],'mode':'PAPER_ONLY','source':'HISTORICAL_REPLAY'}
                db.execute('INSERT INTO requests VALUES(?,?,?)',(request_id,n,json.dumps(result)));db.commit();return result
            except Exception:db.rollback();raise

    def kill(self,enabled):
        if type(enabled)is not bool:raise ValueError('Estado inválido')
        with closing(sqlite3.connect(self.path,timeout=20)) as db:
            db.execute('BEGIN IMMEDIATE');s=json.loads(db.execute('SELECT payload FROM cycle WHERE id=1').fetchone()[0]);s['kill_switch']=enabled
            db.execute('UPDATE cycle SET payload=? WHERE id=1',(json.dumps(s),));self._event(db,s['cursor'],'KILL_SWITCH',{'enabled':enabled});db.commit()
        return {'enabled':enabled,'note':'Si hay posición, se cerrará en la siguiente vela procesada; no se inventa un precio actual.'}

    def snapshot(self):
        with closing(sqlite3.connect(self.path)) as db:
            s=json.loads(db.execute('SELECT payload FROM cycle WHERE id=1').fetchone()[0])
            events=[{'seq':seq,'bar':bar,'kind':kind,'detail':json.loads(payload)} for seq,bar,kind,payload in db.execute('SELECT seq,bar,kind,payload FROM events ORDER BY seq DESC LIMIT 60')]
            experiences=[json.loads(r[0]) for r in db.execute('SELECT payload FROM experience ORDER BY rowid DESC LIMIT 20')]
        return {**s,'events':events,'experience':experiences,'total_bars':len(self.candles),'source':'HISTORICAL_REPLAY','mode':'PAPER_ONLY','live_orders_enabled':False,
                'start_time':stamp(self.candles[0]['time']),'market_time':stamp(self.candles[min(s['cursor'],len(self.candles)-1)]['time']+(HOUR if s['finished'] else 0)),
                'source_note':'Histórico recuperado, fuente declarada Binance; no contrastado de nuevo. Saldo virtual en USDT.',
                'policy_note':'Reglas técnicas fijas experimentales, no validadas como estrategia rentable; no son cinco agentes IA independientes.'}
