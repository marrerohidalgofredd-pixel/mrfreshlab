"""Public top-of-book observations and hypothetical liquidation; no orders/account access."""
import hashlib
import json
import time
from decimal import Decimal, localcontext
from urllib.request import urlopen
from budget_preview import number

URL = 'https://data-api.binance.vision/api/v3/ticker/bookTicker?symbols=%5B%22BTCUSDT%22%2C%22EURUSDT%22%5D'
FLAGS = {'mode':'OBSERVATION_ONLY','execution_eligible':False,'live_orders_enabled':False}


def normalize(rows, started, received):
    if any(type(t) is not int or t < 0 for t in (started, received)) or not 0 <= received-started <= 5000:
        raise ValueError('Ventana de recepción inválida o lenta')
    if not isinstance(rows,list) or len(rows)!=2:
        raise ValueError('Se requieren exactamente BTCUSDT y EURUSDT')
    quotes={}
    for row in rows:
        symbol=row['symbol']
        if symbol not in ('BTCUSDT','EURUSDT') or symbol in quotes:
            raise ValueError('Símbolo desconocido o duplicado')
        values={k:number(row[k],k) for k in ('bidPrice','askPrice','bidQty','askQty')}
        if min(values.values()) <= 0 or values['bidPrice'] > values['askPrice']:
            raise ValueError('Libro vacío o cruzado')
        quotes[symbol]={k:str(v) for k,v in values.items()}
    with localcontext() as ctx:
        ctx.prec=40
        fx=quotes['EURUSDT']
        conversion={'unit':'EUR_PER_USDT','debit':str(1/Decimal(fx['bidPrice'])),
                    'credit':str(1/Decimal(fx['askPrice']))}
    return {**FLAGS,'source_url':URL,'started_at':started,'received_at':received,
            'provider_quote_time':None,'quotes':quotes,'fx_indicative':conversion,
            'note':'Hora de recepción, no timestamp de cotización. Comisiones y elegibilidad no verificadas.'}


def fetch():
    started=int(time.time()*1000)
    with urlopen(URL,timeout=10) as response:
        raw=response.read(65537)
    if len(raw)>65536:raise ValueError('Respuesta excesiva')
    received=int(time.time()*1000)
    report=normalize(json.loads(raw),started,received)
    return {**report,'raw_sha256':hashlib.sha256(raw).hexdigest(),'raw_response':raw.decode('utf-8')}


def liquidate(position, observation, costs, now):
    """Mark a hypothetical long using bid and EUR ask, with explicit exit assumptions."""
    blocked={**FLAGS,'status':'BLOCKED','unrealized_pnl_eur':None}
    try:
        if not isinstance(observation,dict) or not isinstance(observation.get('quotes'),dict):
            raise ValueError('Observación mal formada')
        # Revalidate structure; don't trust precomputed conversion or flags.
        rows=[{'symbol':symbol,**values} for symbol,values in observation['quotes'].items()]
        mark=normalize(rows,observation['started_at'],observation['received_at'])
        if observation['source_url']!=URL or type(now) is not int or not 0 <= now-mark['started_at'] <= 5000:
            raise ValueError('Observación caducada, futura o fuente incompatible')
        if position['instrument']!='BINANCE:SPOT:BTCUSDT:1m:UTC':raise ValueError('Instrumento incompatible')
        qty=number(position['quantity_btc'],'quantity'); basis=number(position['cost_basis_eur'],'basis')
        fee=number(costs['exit_fee'],'fee'); slip=number(costs['slippage'],'slippage')
        fixed=number(costs['exit_fixed_eur'],'fixed')
        if qty<=0 or basis<=0 or not 0<=fee<1 or not 0<=slip<1 or fixed<0:
            raise ValueError('Posición o costes inválidos')
        stamp=costs['as_of_ms'];ref=costs['source_ref']
        if type(stamp) is not int or stamp<0 or not 0<=now-stamp<=86400000 or not isinstance(ref,str) or not ref.strip():
            raise ValueError('Costes sin procedencia vigente')
        btc,fx=mark['quotes']['BTCUSDT'],mark['quotes']['EURUSDT']
        with localcontext() as ctx:
            ctx.prec=40
            if qty>Decimal(btc['bidQty']):raise ValueError('Profundidad BTC insuficiente')
            gross_eur=qty*Decimal(btc['bidPrice'])*(1-slip)/Decimal(fx['askPrice'])
            if gross_eur>Decimal(fx['askQty']):raise ValueError('Profundidad EUR insuficiente')
            net=gross_eur*(1-fee)-fixed
            return {**FLAGS,'status':'INDICATIVE','liquidation_eur':str(net),
                    'unrealized_pnl_eur':str(net-basis),'costs_verified':False,
                    'received_at':mark['received_at'], 'provider_quote_time':None,
                    'note':'Valoración hipotética; comisión total de salida aportada, no fill ni garantía de liquidez.'}
    except (KeyError,TypeError,ValueError) as exc:
        return {**blocked,'reason':str(exc)}


if __name__=='__main__':
    import argparse
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    result=fetch()
    # Explicit archive, refuse overwriting earlier observations.
    with args.output.open('x',encoding='utf-8') as output:
        json.dump(result,output,ensure_ascii=False,indent=2)
    print(json.dumps({k:v for k,v in result.items() if k!='raw_response'},ensure_ascii=False))
