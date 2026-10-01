"""Explicit diagnostic policy; does not relax the frozen A-03 protocol."""
from bisect import bisect_left
import hashlib,json
from pathlib import Path
from research_gap import validate
from temporal_validation import month_shift,iso,candidates

POLICY='GAP_DIAGNOSTIC_V1'

def validate_policy(data,policy):
    validate(data)
    if not isinstance(policy,dict) or set(policy)!={'id','partial_times','source_manifest_sha256'} or policy['id']!=POLICY:
        raise ValueError('Política de interrupciones inválida')
    times={b['time'] for b in data}
    partial=policy['partial_times']
    if not isinstance(partial,list) or any(type(t) is not int or t not in times for t in partial) or len(set(partial))!=len(partial):
        raise ValueError('Metadatos de velas parciales inválidos')
    h=policy['source_manifest_sha256']
    if not isinstance(h,str) or len(h)!=64 or any(c not in '0123456789abcdef' for c in h):raise ValueError('Huella de manifiesto requerida')

def gap_plan(data):
    validate(data)
    first,end=data[0]['time'],data[-1]['time']+3600000
    out={'status':'DIAGNOSTIC_ONLY','protocol':POLICY,'windows':[],'folds':[],
         'reason':'Cobertura de calendario con interrupciones: no satisface continuidad A-03'}
    if end<month_shift(first,48):return out
    cuts=[first,month_shift(end,-24),month_shift(end,-12),end]
    if cuts[1]<month_shift(first,24):return out
    times=[b['time'] for b in data]
    for i,name in enumerate(('development','validation','final_blocked')):
        out['windows'].append({'name':name,'start':bisect_left(times,cuts[i]),'end':bisect_left(times,cuts[i+1]),
                               'start_time':iso(cuts[i]),'end_exclusive':iso(cuts[i+1])})
    return out

def create_expanded(store,title):
    folder=Path(__file__).resolve().parent/'data/history/BTCUSDT_1h_2022-09_2026-08'
    raw=(folder/'manifest.json').read_bytes();m=json.loads(raw)
    source=folder/'candles.json'
    if hashlib.sha256(source.read_bytes()).hexdigest()!=m['normalized_sha256']:raise ValueError('Fuente ampliada alterada')
    policy={'id':POLICY,'partial_times':[b['open_time_ms'] for b in m['integrity']['short_close_bars']],
            'source_manifest_sha256':hashlib.sha256(raw).hexdigest()}
    return store.create(title,source,'BTCUSDT / BINANCE SPOT / 1H',
                        '48 archivos oficiales auditados; diagnóstico repetido de v0.28 para verificar integración, no evidencia independiente',
                        items=[c for c in candidates() if c['config']['stop_atr']==2],
                        final_usage='reused',gap_policy=policy)
