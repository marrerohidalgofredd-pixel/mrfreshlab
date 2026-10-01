"""Explicit historical context, separate from local department readiness."""
from copy import deepcopy
def replay_world(local,cycle,catalog):
    result=deepcopy(local);result['source']='HISTORICAL_REPLAY'
    result['staff']=[{**s,'occupied':False,'status':'pending','reason':'Este replay no genera informes departamentales locales.'} for s in result['staff']]
    result['occupied_desks']=0
    states={'laboratorio':bool(catalog['items']),'memoria':True,'consejo':bool(cycle['last_decision']),
            'riesgo':bool(cycle['last_risk']),'ejecucion':bool(cycle['position']) or cycle['closed_trades']>0,'experiencia':cycle['closed_trades']>0}
    notes={'laboratorio':f"{len(catalog['items'])} fichas históricas en catálogo.",'memoria':'Sesión histórica persistente.',
           'consejo':'Decisión de cinco reglas correlacionadas, no cinco agentes independientes.',
           'riesgo':'Control de riesgo del replay; disponibilidad no significa aprobación.',
           'ejecucion':'Operaciones simuladas del replay; cuentas locales separadas.',
           'experiencia':f"{cycle['closed_trades']} cierres guardados; sin aprendizaje automático."}
    for r in result['rooms']:
        r.update(ready=states.get(r['id'],False),status='equipped' if states.get(r['id'],False) else 'reserved')
        if r['id'] in states:r.update(requirement=notes[r['id']],activation='historical_evidence')
    result['equipped_rooms']=sum(r['ready'] for r in result['rooms'])
    result['note']='HISTÓRICO PAPER. Las salas representan registros del replay, no actividad de mercado actual.'
    return result
