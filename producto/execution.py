"""Persistent PAPER accounts and copier model. No network, credentials or live orders.

This is an internal rehearsal of leader/follower routing, not a Tradesyncer API.
Risk checks use realized balance plus worst-case open stop risk. No live marks.
"""
from __future__ import annotations
import copy, hashlib, json, math, sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from decision_council import decide

ROUTES={'PAPER','BINANCE','MT5','FUTURES'}

def number(value, name, *, positive=False):
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or (positive and value<=0):
        raise ValueError(f'{name}: número finito inválido')
    return float(value)

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def validate_config(config):
    if config.get('mode')!='PAPER_ONLY':raise ValueError('Solo PAPER_ONLY')
    accounts=config.get('accounts');groups=config.get('groups');instruments=config.get('instruments')
    if not isinstance(accounts,list) or not isinstance(groups,list) or not isinstance(instruments,dict):raise ValueError('Configuración incompleta')
    ids=set()
    for symbol,instrument in instruments.items():
        if not isinstance(symbol,str) or not symbol:raise ValueError('Símbolo inválido')
        for key in ('point_value','tick_size'):number(instrument[key],key,positive=True)
        for key in ('fee_per_contract','slippage_ticks'):
            if number(instrument[key],key)<0:raise ValueError('Coste negativo')
    for a in accounts:
        if not isinstance(a['id'],str) or not a['id'] or a['id'] in ids:raise ValueError('Cuenta duplicada/inválida')
        ids.add(a['id'])
        for k in ('capital','daily_loss_limit','max_drawdown','max_risk_pct'):number(a[k],k,positive=True)
        if a['max_risk_pct']>100 or a['max_drawdown']>=a['capital']:raise ValueError('Límite inválido')
        if type(a['max_contracts']) is not int or a['max_contracts']<1:raise ValueError('Contratos inválidos')
        if a['route'] not in ROUTES or type(a['enabled']) is not bool or type(a['rules_complete']) is not bool or type(a['news_blocked']) is not bool:raise ValueError('Estado de cuenta inválido')
        if not isinstance(a['allowed_symbols'],list) or not a['allowed_symbols'] or any(s not in instruments for s in a['allowed_symbols']):raise ValueError('Instrumentos no definidos')
    members=set();group_ids=set()
    for g in groups:
        if not isinstance(g['id'],str) or not g['id'] or g['id'] in group_ids:raise ValueError('Grupo duplicado/inválido')
        group_ids.add(g['id']);entries=[{'account':g['leader'],'ratio':1,'symbols':{}}]+g['followers']
        for e in entries:
            aid=e['account']
            if aid not in ids or aid in members:raise ValueError('Cuenta desconocida o en varios puestos/grupos')
            members.add(aid);number(e['ratio'],'ratio',positive=True)
            for origin,target in e.get('symbols',{}).items():
                if origin not in instruments or target not in instruments:raise ValueError('Mapeo desconocido')
                if instruments[origin]['price_family']!=instruments[target]['price_family']:raise ValueError('Mapeo entre precios incompatibles')
    return config

class BlockedExecutor:
    def execute(self,*args,**kwargs):raise RuntimeError('Adaptador real no implementado: PAPER_ONLY')
class BinanceExecutor(BlockedExecutor):pass
class MT5Executor(BlockedExecutor):pass
class FuturesExecutor(BlockedExecutor):pass

class PropFirmManager:
    """Only configured hypothetical limits, not certified prop-firm compliance."""
    @staticmethod
    def check(account, ledger, symbol, qty, risk, council_cap):
        reasons=[]
        if not account['enabled']:reasons.append('Cuenta desactivada')
        if not account['rules_complete']:reasons.append('Reglas incompletas')
        if account['news_blocked']:reasons.append('Bloqueo de noticias declarado')
        if symbol not in account['allowed_symbols']:reasons.append('Símbolo no permitido')
        positions=ledger['positions']
        reserved=sum(p['risk_reserved'] for p in positions)
        if qty+sum(p['quantity'] for p in positions)>account['max_contracts']:reasons.append('Máximo de contratos agregado')
        total=risk+reserved
        if total>ledger['balance']*min(account['max_risk_pct'],council_cap)/100:reasons.append('Presupuesto de riesgo agregado')
        if ledger['day_start']-ledger['balance']+total>account['daily_loss_limit']:reasons.append('Límite de pérdida diaria')
        if ledger['peak_balance']-ledger['balance']+total>account['max_drawdown']:reasons.append('Límite de drawdown')
        if ledger['balance']<=0:reasons.append('Saldo insuficiente')
        return reasons

class AccountManager:
    def __init__(self,config):
        self.config=validate_config(copy.deepcopy(config))
        self.accounts={a['id']:a for a in self.config['accounts']}
        self.groups={g['id']:g for g in self.config['groups']}

class TradesyncerPlan:
    """Manual setup reference only; no API or import format is assumed."""
    @staticmethod
    def export(config,source):
        manager=AccountManager(config)
        return {'format':'MRFRESH_SETUP_REFERENCE_V1','mode':'PAPER_ONLY','source':source,
                'connected':False,'importable_into_tradesyncer':False,
                'workflow':'MRFRESH -> futuro adaptador broker -> cuenta líder -> Tradesyncer -> seguidoras',
                'groups':manager.config['groups'],'account_profiles':manager.config['accounts'],
                'pending':['Seleccionar broker y verificar soporte vigente','Implementar y probar adaptador con cuenta de simulación',
                           'Configurar conexiones, contratos, líder y seguidoras en Tradesyncer',
                           'Contrastar ratios y reglas vigentes de cada cuenta','Implementar conciliación de fills, rechazos y desconexiones'],
                'note':'Referencia de configuración manual. La simulación atómica local no representa garantías del copiador externo.',
                'sources':['https://help.tradesyncer.com/en/articles/13905214-copy-trading-essentials',
                           'https://help.tradesyncer.com/en/articles/16102181-how-to-set-up-tradesyncer',
                           'https://help.tradesyncer.com/en/articles/12332830-how-to-create-and-manage-copy-trading-groups']}

class ExecutionRouter:
    def __init__(self,path,config,*,source='LOCAL_PAPER'):
        if source not in ('LOCAL_PAPER','DEMO_SYNTHETIC'):raise ValueError('Fuente desconocida')
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        self.manager=AccountManager(config);self.config=self.manager.config;self.source=source
        with closing(sqlite3.connect(self.path)) as db:
            db.execute('CREATE TABLE IF NOT EXISTS ledger (id INTEGER PRIMARY KEY CHECK(id=1), payload TEXT NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS requests (id TEXT PRIMARY KEY, fingerprint TEXT NOT NULL, result TEXT NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS events (seq INTEGER PRIMARY KEY, at TEXT NOT NULL, kind TEXT NOT NULL, payload TEXT NOT NULL)')
            existing=db.execute('SELECT payload FROM ledger WHERE id=1').fetchone()
            if existing:
                state=json.loads(existing[0])
                if state['config_hash']!=digest(self.config) or state['source']!=source:raise ValueError('Configuración/fuente cambió: conserva esta base y usa una nueva, no se reinician saldos')
            else:
                day=datetime.now(timezone.utc).date().isoformat()
                state={'config_hash':digest(self.config),'source':source,'day':day,'kill_switch':False,'consumed_intents':[],
                       'accounts':{a['id']:{'balance':a['capital'],'day_start':a['capital'],'peak_balance':a['capital'],'positions':[]} for a in self.config['accounts']}}
                db.execute('INSERT INTO ledger VALUES (1,?)',(json.dumps(state),))
            db.commit()

    def _transaction(self,request_id,payload,operation):
        if not isinstance(request_id,str) or not 1<=len(request_id)<=128:raise ValueError('Identificador requerido (1–128 caracteres)')
        fingerprint=digest(payload)
        with closing(sqlite3.connect(self.path,timeout=20)) as db:
            try:
                db.execute('BEGIN IMMEDIATE')
                existing=db.execute('SELECT fingerprint,result FROM requests WHERE id=?',(request_id,)).fetchone()
                if existing:
                    if existing[0]!=fingerprint:raise ValueError('Idempotency conflict: mismo ID con contenido diferente')
                    return {**json.loads(existing[1]),'replayed':True}
                state=json.loads(db.execute('SELECT payload FROM ledger WHERE id=1').fetchone()[0])
                day=datetime.now(timezone.utc).date().isoformat()
                if state['day']!=day:
                    # Conservative: open risk carries over; only realized daily baseline resets at UTC midnight.
                    for a in state['accounts'].values():a['day_start']=a['balance']
                    state['day']=day
                result=operation(state)
                result.update(mode='PAPER_ONLY',source=self.source,live_order=False,request_id=request_id)
                encoded=json.dumps(result,allow_nan=False,ensure_ascii=False)
                db.execute('UPDATE ledger SET payload=? WHERE id=1',(json.dumps(state,allow_nan=False),))
                db.execute('INSERT INTO requests VALUES (?,?,?)',(request_id,fingerprint,encoded))
                db.execute('INSERT INTO events(at,kind,payload) VALUES (?,?,?)',(datetime.now(timezone.utc).isoformat(),payload['action'],encoded))
                db.commit();return result
            except Exception:db.rollback();raise

    def snapshot(self):
        with closing(sqlite3.connect(self.path)) as db:
            state=json.loads(db.execute('SELECT payload FROM ledger WHERE id=1').fetchone()[0])
            events=[{'seq':r[0],'at':r[1],'kind':r[2],**json.loads(r[3])} for r in db.execute('SELECT seq,at,kind,payload FROM events ORDER BY seq DESC LIMIT 30')]
        return {**state,'mode':'PAPER_ONLY','live_orders_enabled':False,'tradesyncer_connected':False,
                'groups':self.config['groups'],'account_config':self.config['accounts'],'events':events,
                'valuation':'Saldo realizado; sin cotización ni PnL flotante. Riesgo abierto reservado hasta el stop con costes.',
                'compliance':'Límites hipotéticos configurados. No certifica reglas de firmas ni reproduce su drawdown intradía.'}

    def set_kill(self,enabled,request_id):
        if type(enabled) is not bool:raise ValueError('Estado de kill switch inválido')
        def op(s):s['kill_switch']=enabled;return {'status':'BLOCKED' if enabled else 'READY','kill_switch':enabled,'note':'Bloquea aperturas. Los cierres PAPER siguen permitidos.'}
        return self._transaction(request_id,{'action':'kill','enabled':enabled},op)

    def _plan(self,state,reports,order):
        reasons=[];orders=[]
        decision=decide(reports).to_dict()
        risk=reports.get('riesgo',{})
        if state['kill_switch']:reasons.append('Global Kill Switch activo')
        if decision['decision'] not in ('LONG','SHORT') or decision['risk_veto'] or decision['quorum']<decision['quorum_required']:reasons.append('Council no autoriza una dirección')
        if risk.get('status')!='ok' or risk.get('allow_trade') is not True or risk.get('kill_switch') is True or risk.get('risk_veto') is True:reasons.append('Riesgo no aprobó explícitamente')
        try:
            cap=number(risk.get('max_risk_pct'),'max_risk_pct',positive=True)
            if decision['max_risk_pct'] is not None:cap=min(cap,number(decision['max_risk_pct'],'Council cap',positive=True))
        except ValueError:
            cap=0;reasons.append('Falta un límite positivo explícito de Riesgo')
        group=self.manager.groups.get(order.get('group'))
        if not group:raise ValueError('Grupo desconocido')
        if order.get('side')!=decision['decision']:reasons.append('Dirección distinta del Council')
        if order.get('live_order',False) is not False:reasons.append('Órdenes reales bloqueadas')
        if order.get('route','FUTURES') not in ROUTES:raise ValueError('Ruta desconocida')
        if type(order.get('quantity')) is not int or order['quantity']<1:raise ValueError('Contratos enteros positivos requeridos')
        symbol=order.get('symbol');entry=number(order.get('entry'),'entrada',positive=True);stop=number(order.get('stop'),'stop',positive=True)
        if self.source=='LOCAL_PAPER':
            for key in {v['department'] for v in decision['votes']}|{'riesgo'}:
                report=reports.get(key,{})
                if report.get('symbol')!=symbol:reasons.append(f'{key}: informe sin vinculación al símbolo')
                try:
                    stamp=datetime.fromisoformat(report['as_of'])
                    age=(datetime.now(timezone.utc)-stamp).total_seconds()
                    if not 0<=age<=300:raise ValueError('stale')
                except (KeyError,ValueError,TypeError):reasons.append(f'{key}: informe caducado o sin fecha UTC')
        direction=1 if order.get('side')=='LONG' else -1
        if (entry-stop)*direction<=0:reasons.append('Stop del lado incorrecto')
        if symbol not in self.config['instruments']:raise ValueError('Símbolo desconocido')
        signal_key=digest({'group':group['id'],'council':decision['input_hash'],'symbol':symbol})
        if signal_key in state['consumed_intents']:reasons.append('Decisión ya ejecutada para este grupo y símbolo')
        for member in [{'account':group['leader'],'ratio':1,'symbols':{}}]+group['followers']:
            a=self.manager.accounts[member['account']];mapped=member.get('symbols',{}).get(symbol,symbol)
            spec=self.config['instruments'][mapped];qty=order['quantity']*member['ratio']
            if not float(qty).is_integer() or qty<1:reasons.append(f'{a["id"]}: ratio produce contratos fraccionarios');continue
            qty=int(qty);tick=spec['tick_size']
            if any(abs(v/tick-round(v/tick))>1e-7 for v in (entry,stop)):reasons.append(f'{a["id"]}: precio fuera del tick')
            slip=spec['slippage_ticks']*tick
            fill=entry+direction*slip;stop_fill=stop-direction*slip
            if fill<=0 or stop_fill<=0:reasons.append('Precio simulado inválido')
            fee=qty*spec['fee_per_contract']
            risk_amount=(abs(fill-stop_fill)*spec['point_value']*qty)+fee*2
            issues=PropFirmManager.check(a,state['accounts'][a['id']],mapped,qty,risk_amount,cap)
            reasons.extend(f'{a["id"]}: {r}' for r in issues)
            orders.append({'account':a['id'],'symbol':mapped,'quantity':qty,'side':order['side'],'entry':fill,'stop':stop,
                           'risk_reserved':risk_amount-fee,'entry_fee':fee,'point_value':spec['point_value'],'group':group['id'],
                           'position_id':signal_key+':'+a['id'],'requested_route':a['route'],'effective_route':'PAPER'})
        return {'status':'DENIED' if reasons else 'READY','reasons':reasons,'orders':orders,'council':decision,'signal_key':signal_key,'source':self.source,'mode':'PAPER_ONLY'}

    def preview(self,reports,order):
        return self._plan(self.snapshot(),reports,order)

    def open(self,reports,order,request_id):
        def op(state):
            plan=self._plan(state,reports,order)
            if plan['status']=='DENIED':return plan
            for o in plan['orders']:
                a=state['accounts'][o['account']];a['balance']-=o['entry_fee'];a['positions'].append(o)
            state['consumed_intents'].append(plan['signal_key'])
            return {**plan,'status':'PAPER_FILLED','note':'Simulación atómica interna; no enviada al broker ni a Tradesyncer.'}
        return self._transaction(request_id,{'action':'open','reports':reports,'order':order},op)

    def close_group(self,group_id,prices,request_id):
        if group_id not in self.manager.groups:raise ValueError('Grupo desconocido')
        def op(state):
            fills=[]
            for aid,a in state['accounts'].items():
                for p in list(a['positions']):
                    if p['group']!=group_id:continue
                    price=number(prices.get(p['symbol']),'precio de cierre',positive=True)
                    spec=self.config['instruments'][p['symbol']];tick=spec['tick_size']
                    if abs(price/tick-round(price/tick))>1e-7:raise ValueError('Cierre fuera del tick')
                    direction=1 if p['side']=='LONG' else -1
                    fill=price-direction*spec['slippage_ticks']*tick
                    if fill<=0:raise ValueError('Cierre inválido')
                    fee=p['quantity']*spec['fee_per_contract']
                    gross=(fill-p['entry'])*direction*p['point_value']*p['quantity']
                    a['balance']+=gross-fee;a['positions'].remove(p);a['peak_balance']=max(a['peak_balance'],a['balance'])
                    fills.append({'account':aid,'symbol':p['symbol'],'quantity':p['quantity'],'exit':fill,'net_pnl':gross-fee-p['entry_fee'],'position_id':p['position_id']})
            return {'status':'PAPER_CLOSED' if fills else 'NO_POSITIONS','fills':fills}
        return self._transaction(request_id,{'action':'close','group':group_id,'prices':prices},op)

PaperExecutor=ExecutionRouter

def demo_config():
    instruments={s:{'point_value':v,'tick_size':.25,'slippage_ticks':1,'fee_per_contract':fee,'price_family':'NASDAQ_INDEX'} for s,v,fee in [('NQ',20,2.5),('MNQ',2,.5)]}
    accounts=[{'id':aid,'capital':50000,'daily_loss_limit':1000,'max_drawdown':2000,'max_risk_pct':1,
               'max_contracts':5,'route':'FUTURES','enabled':True,'rules_complete':True,'news_blocked':False,'allowed_symbols':['NQ','MNQ']} for aid in ['DEMO_LEADER','DEMO_MICRO_1','DEMO_MICRO_2']]
    return {'mode':'PAPER_ONLY','instruments':instruments,'accounts':accounts,'groups':[{'id':'DEMO_GROUP','leader':'DEMO_LEADER','followers':[
        {'account':'DEMO_MICRO_1','ratio':2,'symbols':{'NQ':'MNQ'}},{'account':'DEMO_MICRO_2','ratio':1,'symbols':{'NQ':'MNQ'}}]}]}

def demo_reports():
    reports={key:{'status':'ok','signal':'LONG','confidence':.8,'reason':'FIXTURE SINTÉTICA, no análisis de mercado'} for key in ['tecnico','macro','patrones','cartera','seleccion']}
    reports['riesgo']={'status':'ok','allow_trade':True,'max_risk_pct':1,'reason':'Aprobación de fixture PAPER'}
    return reports

def run_demo(router,request_id):
    if router.source!='DEMO_SYNTHETIC':raise ValueError('Demo solo en base separada')
    opened=router.open(demo_reports(),{'group':'DEMO_GROUP','symbol':'NQ','side':'LONG','quantity':1,'entry':20000,'stop':19990},request_id+':open')
    if opened['status']!='PAPER_FILLED':return {'open':opened,'close':None}
    closed=router.close_group('DEMO_GROUP',{'NQ':20010,'MNQ':20010},request_id+':close')
    return {'open':opened,'close':closed}
