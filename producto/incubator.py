"""Five-year research intake gates for exact instruments. No approval or execution."""
from datetime import datetime, timezone
from temporal_validation import month_shift, PROTOCOL

MARKETS = {
    'btc': 'BINANCE:SPOT:BTCUSDT:1h:UTC',
    'gold': 'DUKASCOPY:XAUUSD:1h:UTC',
    'nasdaq': 'DUKASCOPY:USATECHIDXUSD:1h:UTC',
    'sp500': 'DUKASCOPY:USA500IDXUSD:1h:UTC',
}


def intake(market, evidence):
    """Conservative queue triage, not independent certification of supplied evidence."""
    if market not in MARKETS:raise ValueError('Mercado no registrado')
    blockers=[]
    if evidence.get('instrument') != MARKETS[market]:blockers.append('INSTRUMENT_MISMATCH')
    try:
        dates=[datetime.fromisoformat(evidence[k]) for k in ('start','end_exclusive')]
        if any(d.tzinfo is None or d.utcoffset().total_seconds()!=0 for d in dates):raise ValueError('UTC required')
        first,last=[int(d.timestamp()*1000) for d in dates]
        if last<month_shift(first,60):blockers.append('LESS_THAN_60_MONTHS')
        if last<=first:raise ValueError('Invalid range')
        final_start=month_shift(last,-12); validation_start=month_shift(last,-24)
        windows=[{'phase':name,'start':datetime.fromtimestamp(a/1000,timezone.utc).isoformat(),
                  'end_exclusive':datetime.fromtimestamp(b/1000,timezone.utc).isoformat()}
                 for name,a,b in (('development',first,validation_start),('validation',validation_start,final_start),('final',final_start,last))]
        if validation_start<month_shift(first,36) and 'LESS_THAN_60_MONTHS' not in blockers:
            blockers.append('DEVELOPMENT_TOO_SHORT')
    except (KeyError,ValueError,TypeError,OverflowError):
        windows=[];blockers.append('DATES_UNKNOWN')
    for field,code in (('integrity_verified','DATA_INTEGRITY'),('calendar_verified','CALENDAR'),
                       ('costs_verified','COSTS'),('product_model_verified','PRODUCT_MODEL')):
        if evidence.get(field) is not True:blockers.append(code)
    source_hash=evidence.get('dataset_sha256','')
    if not isinstance(source_hash,str) or len(source_hash)!=64 or any(c not in '0123456789abcdef' for c in source_hash):
        blockers.append('DATASET_HASH')
    final=evidence.get('final_independent') is True
    return {'protocol':PROTOCOL,'market':market,'instrument':MARKETS[market],
            'status':'DATA_OR_MODEL_REQUIRED' if blockers else 'READY_FOR_RESEARCH_REVIEW',
            'blockers':blockers,'windows':windows if 'LESS_THAN_60_MONTHS' not in blockers else [],
            'final_blockers':[] if final else ['FINAL_ALREADY_USED_OR_UNKNOWN'],
            'trial_budget':12,'max_finalists':1,'paper_review_eligible':False,
            'execution_eligible':False,'live_orders_enabled':False,
            'note':'Entrada a revisión de investigación; evidencia declarada, no aprobación de estrategia.'}
