"""Read-only n8n workflow generator, bound to one local service identity."""
import hashlib
import json
from pathlib import Path


def workflow(root, port=8809):
    root = Path(root).resolve()
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError('Puerto inválido')
    instance = hashlib.sha256(str(root).casefold().encode()).hexdigest()[:16]
    base = f'http://127.0.0.1:{port}'
    def node(name, kind, params, x, y=0, version=1):
        return {'id': name, 'name': name, 'type': 'n8n-nodes-base.'+kind,
                'typeVersion': version, 'parameters': params, 'position': [x,y]}
    def http(name, route, x):
        return node(name, 'httpRequest', {'url':base+route,'options':{'timeout':10000}}, x, version=4.2)
    # Strict equality rejects missing booleans and string values, not only true.
    condition = '={{ $json.service === "MRFRESHlab" && $json.instance_id === '+json.dumps(instance)+' && $json.mode === "PAPER_ONLY" && $json.source === "local" && $json.live_orders_enabled === false }}'
    nodes=[node('Consultar manualmente','manualTrigger',{},0),
           http('Identidad del servicio','/api/system',240),
           node('Validar instancia','if',{'conditions':{'boolean':[{'value1':condition,'operation':'equal','value2':True}]},'combineOperation':'all'},480),
           http('Replay histórico, no mercado actual','/api/cycle',720),
           http('Investigación pendiente de revisión','/api/research',960),
           http('Diagnóstico PAPER actual, no autorización','/api/paper-readiness',1200),
           node('Detener por instancia incorrecta','stopAndError',{'errorMessage':'La instancia no coincide con MRFRESHlab local PAPER_ONLY. No consultar otra versión automáticamente.'},720,240)]
    def edge(name):return {'node':name,'type':'main','index':0}
    return {'id':'mrfreshPaperStatus','name':'MRFRESHlab — lectura unificada de investigación e histórico',
            'active':False,'nodes':nodes,'settings':{'executionOrder':'v1'},
            'connections':{
                'Consultar manualmente':{'main':[[edge('Identidad del servicio')]]},
                'Identidad del servicio':{'main':[[edge('Validar instancia')]]},
                'Validar instancia':{'main':[[edge('Replay histórico, no mercado actual')],[edge('Detener por instancia incorrecta')]]},
                'Replay histórico, no mercado actual':{'main':[[edge('Investigación pendiente de revisión')]]},
                'Investigación pendiente de revisión':{'main':[[edge('Diagnóstico PAPER actual, no autorización')]]}}}


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8809)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    args.output.write_text(json.dumps(workflow(Path(__file__).resolve().parent,args.port),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
