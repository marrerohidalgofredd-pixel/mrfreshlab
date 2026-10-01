"""Read-only visual capability map. No unlocking based on filenames alone."""
from datetime import datetime, timezone
ROOMS=(
 ('laboratorio','Laboratorio histórico','lab','Histórico válido y resultados calculados','Analista y banco de pruebas con pantallas históricas'),
 ('memoria','Data & Memory','memory','Servicio de memoria y estado persistente disponibles','Biblioteca, servidores y terminal de validación'),
 ('consejo','Decision Council','council','Quórum de votos válidos para el ciclo','Mesa de reunión con representantes y panel de decisión'),
 ('riesgo','Control de riesgo','risk','Análisis de riesgo válido en la bandeja local','Puesto de control y panel de límites; no implica autorización'),
 ('ejecucion','Ejecución PAPER','execution','Cuentas locales PAPER configuradas y habilitadas','Operador y consolas de cuentas simuladas'),
 ('brokers','Conexiones de mercado','brokers','Adaptadores implementados, conexión y conciliación verificadas','Terminales Binance/MT5/Futures y enlaces de datos'),
 ('experiencia','Memoria de experiencia','experience','Módulo decisión → resultado → aprendizaje implementado','Archivo de resultados y estación de evaluación'),
 ('tesoreria','Tesorería','treasury','Módulo de tesorería y saldos conciliados implementados','Caja de control, gestor y tablero de liquidez'),
 ('multi_activo','Investigación multiactivo','multi','Comparación validada de diez acciones y estrategias','Mesa de selección y pantallas comparativas'),
 ('fondeo','Cuentas de fondeo','prop','Reglas vigentes completas y validación por firma implementadas','Puestos de cumplimiento y gestión de evaluaciones'),
)

def world_state(state, *, lab_available=False):
    research=state.get('research',{}).get('analyses',{})
    demo=state.get('presentation',{}).get('source')=='DEMO_SYNTHETIC'
    execution=state.get('execution',{})
    # Demonstration reports never activate local departments or future functionality.
    staff=[]
    for d in state.get('departments',[]):
        analysis=research.get(d['key'],{})
        ready=not demo and analysis.get('status')=='ready'
        staff.append({'key':d['key'],'label':d['label'],'occupied':ready,
                      'status':'ready' if ready else ('invalid' if analysis.get('status')=='invalid' else 'pending'),
                      'reason':analysis.get('detail','Sin análisis local validado'),
                      'required_files':analysis.get('files',[]),'source':analysis.get('source'),
                      'date':analysis.get('date'),'signature':analysis.get('signature')})
    council=state.get('council',{})
    requirements={
        'laboratorio':lab_available,
        'memoria':isinstance(state.get('memory_network'),dict),
        'consejo':not demo and council.get('quorum',0)>=council.get('quorum_required',5),
        'riesgo':not demo and research.get('riesgo',{}).get('status')=='ready',
        'ejecucion':any(a.get('enabled') for a in execution.get('account_config',[])),
    }
    rooms=[{'id':key,'label':label,'kind':kind,'ready':bool(requirements.get(key,False)),
            'status':'equipped' if requirements.get(key,False) else 'reserved',
            'requirement':requirement,'future_equipment':equipment,
            'activation':'automatic_from_validated_state' if key in requirements else 'requires_future_implementation'}
           for key,label,kind,requirement,equipment in ROOMS]
    return {'version':'0.16','source':'LOCAL_CAPABILITIES','read_only':True,'rooms':rooms,'staff':staff,
            'occupied_desks':sum(x['occupied'] for x in staff),'total_desks':10,
            'equipped_rooms':sum(r['ready'] for r in rooms),'total_rooms':len(rooms),
            'preview_changes_backend':False,'generated_at':datetime.now(timezone.utc).isoformat(),
            'note':'Personajes y movimientos ilustran el estado; no representan nuevas operaciones ni agentes autónomos adicionales.'}
