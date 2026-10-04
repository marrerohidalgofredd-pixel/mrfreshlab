"""Gap-aware historical diagnostic; never repairs prices or certifies an interrupted position."""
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
        if c['time'] % HOUR or (i and c['time'] <= candles[i-1]['time']):
            raise ValueError('Hay huecos, duplicados o fechas fuera de orden')
        if not (0 < c['low'] <= min(c['open'], c['close']) <= max(c['open'], c['close']) <= c['high']) or c['volume'] < 0:
            raise ValueError('OHLCV inconsistente')
    if candles[-1]['time'] + HOUR > datetime.now(timezone.utc).timestamp()*1000:
        raise ValueError('La última vela aún no ha cerrado')
    return candles

def opinions(candles, index, partial_times=()):
    """Only values through index may affect this close-time decision."""
    if index < 100:
        return {'trend':0,'breakout':0,'reversion':0,'ensemble':0,'atr':0}
    history = candles[index-100:index+1]
    if any(b['time'] in partial_times for b in history) or any(b['time'] != a['time'] + HOUR for a,b in zip(history,history[1:])):
        return {'trend':0,'breakout':0,'reversion':0,'ensemble':0,'atr':0}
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

def simulate(candles, strategy, start, end, *, config=Config(), signals=None, liquidate=True, partial_times=()):
    validate(candles)
    if signals is not None:raise ValueError('Señales externas no permitidas en diagnóstico con huecos')
    if any(type(t) is not int or t % HOUR for t in partial_times):raise ValueError('Fecha de vela parcial inválida')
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
    incidents = []
    interrupted = False
    last_processed = start-1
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
        discontinuity = bar['time'] != candles[i-1]['time'] + HOUR or candles[i-1]['time'] in partial_times
        if discontinuity:
            incidents.append({'kind':'MISSING_OR_PARTIAL_INTERVAL','detected_time':candles[i-1]['time']+HOUR,
                              'resume_time':bar['time'],'open_quantity':qty,
                              'action':'STOP_UNRESOLVED_POSITION' if qty else 'RESET_WARMUP'})
            if qty:
                interrupted = True
                break
        previous = ({'trend':0,'breakout':0,'reversion':0,'ensemble':0,'atr':0} if discontinuity else opinions(candles, i-1, partial_times))
        signal = previous[strategy]
        if bar['time'] in partial_times:
            # Do not use an incomplete bar to manufacture an exit or skip a
            # would-be entry profitably. Even the final window bar must block.
            uncertain = bool(qty) or (not blocked and signal == 1)
            incidents.append({'kind':'PARTIAL_BAR','detected_time':bar['time']+HOUR,
                              'action':'STOP_UNRESOLVED_POSITION' if uncertain else 'RESET_WARMUP',
                              'open_quantity':qty})
            if uncertain:
                interrupted = True
                break
            last_processed = i
            equity.append({'time':bar['time']+HOUR,'equity':cash})
            continue
        last_processed = i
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
            'end_time':candles[last_processed]['time']+HOUR,'initial_cash':config.initial_cash,
            'final_equity':None if interrupted else equity[-1]['equity'],
            'return_pct':None if interrupted else (equity[-1]['equity']/config.initial_cash-1)*100,
            'status':'INCOMPLETE_OPEN_POSITION' if interrupted else 'DIAGNOSTIC_ONLY',
            'last_observed_equity':equity[-1]['equity'] if equity else config.initial_cash,
            'incidents':incidents,'eligible_for_approval':False,
            'policy':'No fills across missing time with an open position; 101 complete consecutive bars before new signals',
            'max_drawdown_close_pct':None if interrupted else dd*100,'fees':fees,'closed_trades':len(trades),
            'win_rate_pct':wins/len(trades)*100 if trades else None,
            'profit_factor':gains/losses if losses else None,'risk_blocked':blocked,
            'trades':trades,'equity':equity,'open_quantity':qty}
