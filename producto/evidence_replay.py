"""Offline reproduction of trusted MRFRESHlab experiment bundles. No orders/network."""
import hashlib,json,sys
from pathlib import Path

def encoded(value):return json.dumps(value,sort_keys=True,ensure_ascii=False,allow_nan=False)

def rebuild(job,raw):
    from research_lab import validate,opinions,simulate,Config,HOUR
    candles=validate(json.loads(raw));signals=[opinions(candles,i) for i in range(len(candles))]
    split=200+int((len(candles)-200)*.7);runs=[]
    expected_layout=[('base','desarrollo',200,split,.0005),('base','evaluacion',split,len(candles),.0005),('costes_altos','desarrollo',200,split,.0015),('costes_altos','evaluacion',split,len(candles),.0015)]
    from dataclasses import asdict
    saved=job['result']['runs']
    if len(saved)!=4:raise ValueError('Se esperaban cuatro escenarios completos')
    for stored,(scenario,window,start,end,slip) in zip(saved,expected_layout):
        cfg=Config(stop_atr=job['config']['stop_atr'],slippage=slip)
        if stored['parameters']!=asdict(cfg) or stored['scenario']!=scenario or stored['window']!=window:raise ValueError('Configuración o ventanas incompatibles')
        result=simulate(candles,job['config']['strategy'],start,end,config=cfg,signals=signals)
        result.update(scenario=scenario,window=window,parameters=asdict(cfg))
        summary={k:v for k,v in result.items() if k not in ('trades','equity')}
        if encoded(summary)!=encoded(stored):raise ValueError('Las métricas reproducidas no coinciden con el experimento guardado')
        result['signals']=[{'bar_index':i,'signal_bar_open_time':candles[i-1]['time'],'available_at':candles[i-1]['time']+HOUR,'execution_bar_open_time':candles[i]['time'],'signal':signals[i-1][job['config']['strategy']],'atr':signals[i-1]['atr']} for i in range(start,end)]
        runs.append(result)
    return runs

def verify(root):
    root=Path(root).resolve();manifest=json.loads((root/'manifest.json').read_text(encoding='utf-8'))
    for name,expected in manifest['files'].items():
        p=(root/name).resolve()
        if not p.is_relative_to(root) or hashlib.sha256(p.read_bytes()).hexdigest()!=expected:raise ValueError('Integridad incorrecta: '+name)
    job=json.loads((root/'job.json').read_text(encoding='utf-8'));raw=(root/'dataset.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=job['config']['source_hash']:raise ValueError('Datos incompatibles')
    engine=hashlib.sha256((root/'experiment_queue.py').read_bytes()+(root/'research_lab.py').read_bytes()).hexdigest()
    if engine!=job['config']['engine_hash']:raise ValueError('Motor incompatible')
    if hashlib.sha256(encoded(job['config']).encode()).hexdigest()!=job['id']:raise ValueError('Identidad incompatible')
    actual=rebuild(job,raw);expected=json.loads((root/'runs.json').read_text(encoding='utf-8'))
    if encoded(actual)!=encoded(expected):raise ValueError('Diferencias en operaciones, curva o señales')
    return {'verified':True,'runs':len(actual),'closed_trades':sum(len(r['trades']) for r in actual),'live_orders_enabled':False}

if __name__=='__main__':
    try:print(json.dumps(verify(Path(__file__).parent),ensure_ascii=False))
    except Exception as exc:print('VERIFICACIÓN FALLIDA: '+str(exc),file=sys.stderr);sys.exit(1)
