"""Deterministic historical PAPER laboratory. No network or order interface."""
from __future__ import annotations
import csv
import hashlib
import json
import math
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, pstdev

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'core_v09/resultados_v05/velas_BTCUSDT_1h_363d_hasta_2026-08-30.json'
HOUR = 3600000
STRATEGIES = {'trend': 'Tendencia', 'breakout': 'Ruptura', 'reversion': 'Reversión a la media', 'ensemble': 'Combinación 2 de 3'}

@dataclass(frozen=True)
class Config:
    initial_cash: float = 10000
    fee: float = .001
    slippage: float = .0005
    max_exposure: float = .25
    risk_per_trade: float = .01
    stop_atr: float = 2
    max_loss: float = .10
    max_holding_bars: int = 72

def validate(candles):
    if not isinstance(candles, list) or len(candles) < 201:
        raise ValueError('Se requieren 201 velas horarias como mínimo')
    for i, c in enumerate(candles):
        if not isinstance(c, dict):
            raise ValueError('Vela inválida')
        for key in ('time','open','high','low','close','volume'):
            value = c.get(key)
            if isinstance(value, bool) or not isinstance(value, (int,float)) or not math.isfinite(value):
                raise ValueError(f'Valor inválido: {key}, vela {i}')
        if c['time'] % HOUR or (i and c['time'] != candles[i-1]['time'] + HOUR):
            raise ValueError('Hay huecos, duplicados o fechas fuera de orden')
        if not (0 < c['low'] <= min(c['open'], c['close']) <= max(c['open'], c['close']) <= c['high']) or c['volume'] < 0:
            raise ValueError('OHLCV inconsistente')
    if candles[-1]['time'] + HOUR > datetime.now(timezone.utc).timestamp()*1000:
        raise ValueError('La última vela aún no ha cerrado')
    return candles

def opinions(candles, index):
    """Only values through index may affect this close-time decision."""
    if index < 100:
        return {'trend':0,'breakout':0,'reversion':0,'ensemble':0,'atr':0}
    history = candles[index-100:index+1]
    closes = [b['close'] for b in history]
    sma20, sma100 = mean(closes[-20:]), mean(closes[-100:])
    trend = 1 if sma20 > sma100 and closes[-1] > sma100 else -1
    high20 = max(b['high'] for b in history[-21:-1])
    low10 = min(b['low'] for b in history[-11:-1])
    breakout = 1 if closes[-1] > high20 else (-1 if closes[-1] < low10 else 0)
    sigma = pstdev(closes[-20:])
    reversion = 1 if sigma and closes[-1] < sma20 - 1.5*sigma else (-1 if closes[-1] >= sma20 else 0)
    votes = (trend, breakout, reversion)
    ensemble = 1 if votes.count(1) >= 2 else (-1 if votes.count(-1) >= 2 else 0)
    atr = mean(max(b['high']-b['low'], abs(b['high']-a['close']), abs(b['low']-a['close'])) for a,b in zip(history[-15:-1],history[-14:]))
    return dict(trend=trend,breakout=breakout,reversion=reversion,ensemble=ensemble,atr=atr)

def simulate(candles, strategy, start, end, *, config=Config(), signals=None, liquidate=True):
    validate(candles)
    if strategy not in STRATEGIES or not 101 <= start < end <= len(candles):
        raise ValueError('Estrategia o intervalo inválido')
    if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in asdict(config).values()):
        raise ValueError('Configuración no finita')
    if not (config.initial_cash > 0 and 0 <= config.fee < 1 and 0 <= config.slippage < 1 and 0 < config.max_exposure <= 1 and 0 < config.risk_per_trade <= 1 and config.stop_atr > 0 and 0 < config.max_loss < 1 and isinstance(config.max_holding_bars,int) and config.max_holding_bars >= 1):
        raise ValueError('Configuración inválida')
    cash, qty, stop = config.initial_cash, 0., None
    entry = None
    trades, equity = [], []
    fees = 0.
    blocked = False
    peak, dd = cash, 0.
    def sell(raw_price, i, reason, phase):
        nonlocal cash, qty, fees, entry, stop
        price = raw_price*(1-config.slippage)
        commission = price*qty*config.fee
        net = price*qty-commission
        fees += commission
        cash += net
        trades.append({**entry, 'exit_time':candles[i]['time']+(HOUR if phase=='close' else 0), 'exit_phase':phase,
                       'exit_price':price,'exit_fee':commission,'pnl':net-entry['cost'], 'reason':reason})
        qty, entry, stop = 0., None, None
    for i in range(start, end):
        bar = candles[i]
        previous = signals[i-1] if signals is not None else opinions(candles, i-1)
        signal = previous[strategy]
        exited = False
        if qty:
            if bar['open'] <= stop:
                sell(bar['open'], i, 'gap_stop', 'open'); exited = True
            elif blocked or signal == -1 or i-entry['entry_index'] >= config.max_holding_bars:
                reason = 'risk_limit' if blocked else ('signal' if signal == -1 else 'time_limit')
                sell(bar['open'], i, reason, 'open'); exited = True
        if not qty and not exited and not blocked and signal == 1:
            price = bar['open']*(1+config.slippage)
            distance = max(previous['atr']*config.stop_atr, price*.001)
            if distance < price:
                expected_stop_net=(price-distance)*(1-config.slippage)*(1-config.fee)
                loss_per_unit=price*(1+config.fee)-expected_stop_net
                qty = min(cash*config.max_exposure/(price*(1+config.fee)), cash*config.risk_per_trade/loss_per_unit)
                fee = price*qty*config.fee
                cost = price*qty+fee
                entry = {'entry_index':i,'signal_time':candles[i-1]['time'], 'entry_time':bar['time'],
                         'entry_price':price,'quantity':qty,'entry_fee':fee,'cost':cost,'stop':price-distance}
                cash -= cost; fees += fee; stop = price-distance
        if qty and bar['low'] <= stop:
            sell(stop, i, 'stop', 'intrabar')
        if liquidate and i == end-1 and qty:
            sell(bar['close'], i, 'end_of_window', 'close')
        value = cash+qty*bar['close']
        peak = max(peak,value)
        dd = max(dd,1-value/peak)
        if value <= config.initial_cash*(1-config.max_loss):
            blocked = True
        equity.append({'time':bar['time']+HOUR, 'equity':value})
    wins = sum(t['pnl']>0 for t in trades)
    gains = sum(max(t['pnl'],0) for t in trades)
    losses = -sum(min(t['pnl'],0) for t in trades)
    return {'strategy':strategy,'name':STRATEGIES[strategy], 'start_time':candles[start]['time'],
            'end_time':candles[end-1]['time']+HOUR,'initial_cash':config.initial_cash,
            'final_equity':equity[-1]['equity'],'return_pct':(equity[-1]['equity']/config.initial_cash-1)*100,
            'max_drawdown_close_pct':dd*100,'fees':fees,'closed_trades':len(trades),
            'win_rate_pct':wins/len(trades)*100 if trades else None,
            'profit_factor':gains/losses if losses else None,'risk_blocked':blocked,
            'trades':trades,'equity':equity,'open_quantity':qty}

def daily(candles):
    groups = {}
    for c in candles:
        groups.setdefault(c['time']//(24*HOUR),[]).append(c)
    result=[]
    for day, bars in groups.items():
        if len(bars)!=24 or bars[0]['time']!=day*24*HOUR:
            continue
        result.append({'date':datetime.fromtimestamp(day*86400,timezone.utc).date(),
                       'open':bars[0]['open'],'high':max(b['high'] for b in bars),
                       'low':min(b['low'] for b in bars),'close':bars[-1]['close'],
                       'volume':sum(b['volume'] for b in bars)})
    return result

def correlations(runs):
    output=[]
    for i,a in enumerate(runs):
        ra=[b['equity']/x['equity']-1 for x,b in zip(a['equity'],a['equity'][1:])]
        for b in runs[i+1:]:
            rb=[y['equity']/x['equity']-1 for x,y in zip(b['equity'],b['equity'][1:])]
            sa,sb=pstdev(ra),pstdev(rb)
            ma,mb=mean(ra),mean(rb)
            corr=mean((x-ma)*(y-mb) for x,y in zip(ra,rb))/(sa*sb) if sa*sb else None
            output.append({'a':a['name'],'b':b['name'],'correlation':corr})
    return output

def build_lab(source=SOURCE, destination=None):
    raw = Path(source).read_bytes()
    candles = validate(json.loads(raw))
    if len(candles)<204:
        raise ValueError('Se requieren al menos 204 velas para separar desarrollo y evaluación')
    signals=[opinions(candles,i) for i in range(len(candles))]
    split=200+int((len(candles)-200)*.70)
    runs=[]
    for scenario, slip in [('base',.0005),('costes_altos',.0015)]:
        for window,start,end in [('desarrollo',200,split),('evaluacion',split,len(candles))]:
            for strategy in STRATEGIES:
                result=simulate(candles,strategy,start,end,config=Config(slippage=slip),signals=signals)
                result.update(window=window,scenario=scenario)
                runs.append(result)
    dailies=daily(candles)
    import sys
    sys.path.insert(0,str(ROOT/'core_v09'))
    from analista_acciones import metric
    technical=metric(dailies) if len(dailies)>=260 else {'status':'pending','available_daily_bars':len(dailies),'required_daily_bars':260}
    metadata={'symbol':'BTCUSDT','currency':'USDT','timeframe':'1h','source_label':'Histórico recuperado de v0.9; fuente declarada Binance Spot',
              'source_file':str(Path(source).relative_to(ROOT)) if Path(source).is_relative_to(ROOT) else Path(source).name,
              'sha256':hashlib.sha256(raw).hexdigest(),'candles':len(candles),'daily_bars':len(dailies),
              'start':datetime.fromtimestamp(candles[0]['time']/1000,timezone.utc).isoformat(),
              'end_exclusive':datetime.fromtimestamp((candles[-1]['time']+HOUR)/1000,timezone.utc).isoformat(),
              'reverified_with_provider':False}
    result={'version':'0.14','mode':'PAPER_ONLY','generated_at':datetime.now(timezone.utc).isoformat(),
            'dataset':metadata,'config':asdict(Config()),'technical':technical,
            'patterns':{'status':'pending','required_daily_bars':500,'available_daily_bars':len(dailies)},
            'portfolio_risk':{'status':'pending','reason':'No se aportó una cartera real; el riesgo del laboratorio se refiere a cuentas virtuales.'},
            'correlations':correlations([r for r in runs if r['scenario']=='base' and r['window']=='evaluacion' and r['strategy']!='ensemble']),
            'runs':runs,'limitations':['Reglas fijas exploratorias, sin aprendizaje ni calibración de confianza.',
                'El tramo final se separa en esta comparación; estos datos ya se usaron en versiones anteriores y no son un holdout virgen.',
                'No demuestra rentabilidad futura. Solo BTC, largos y efectivo; no ranking de diez acciones.',
                'Drawdown observado al cierre de cada hora. Saltos de precio pueden superar el riesgo nominal.',
                'No es la cuenta del usuario ni el saldo del Council. Fuentes históricas no contrastadas de nuevo en red.']}
    if destination is not None:
        destination=Path(destination);destination.mkdir(parents=True,exist_ok=True)
        (destination/'resultados.json').write_text(json.dumps(result,ensure_ascii=False,allow_nan=False),encoding='utf-8')
        with (destination/'operaciones.csv').open('w',newline='',encoding='utf-8-sig') as f:
            fields=['strategy','scenario','window','signal_time','entry_time','exit_time','entry_price','exit_price','quantity','entry_fee','exit_fee','pnl','reason']
            writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');writer.writeheader()
            for run in runs:
                for trade in run['trades']:writer.writerow({**trade,**{k:run[k] for k in ('strategy','scenario','window')}})
    return result

if __name__=='__main__':
    result=build_lab(destination=ROOT/'data/laboratorio')
    for run in result['runs']:
        print(run['scenario'],run['window'],run['strategy'],round(run['return_pct'],3),run['closed_trades'])
