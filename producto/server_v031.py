"""Living Office: additive presentation server; the v0.11 engine is unchanged."""
from __future__ import annotations
import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from integration_v010_to_v011 import MrfreshV011
from research_bridge import LocalResearch
from operacion import identity, render_status
from office_world import world_state
from execution import ExecutionRouter, TradesyncerPlan, demo_config, run_demo
import secrets
import hashlib
from strategy_catalog_v020 import Catalog
from robustness import Robustness
from research_desk import ResearchDesk
from news_context import NewsContext
from finzon_context import FinzonContext
from btc_capture import capture_status
from paper_readiness import assess as assess_paper_readiness
from ui_routes import response as ui_response
from experiment_queue import ExperimentQueue
from evidence_export import export_bundle
from budget_preview import preview as budget_preview
from campaigns import Campaigns
from campaign_gap import create_expanded
from temporal_validation import assess as temporal_assess, render as temporal_render
from office_replay import replay_world
from paper_cycle import PaperCycle
from paper_risk_service import PaperRiskService

ROOT = Path(__file__).resolve().parent

def make_server(port=8765, db_path=None, *, source='local', input_dir=None, accounts_path=None, ledger_path=None, research_network=False, workers=False, bound_socket=None):
    if source not in ('local', 'demo'):
        raise ValueError('Fuente desconocida')
    path = Path(db_path) if db_path else ROOT / 'data' / ('local_memory.db' if source == 'local' else 'demo_memory.db')
    paper_risk = PaperRiskService(path.parent)
    desk = news = queue = None
    class Handler(BaseHTTPRequestHandler):
        def valid_host(self):
            return self.headers.get('Host') in {f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}'}
        def do_POST(self):
            if not self.valid_host() or self.headers.get('X-MRFRESH-Token')!=token:
                return self.send_body(403,'application/json',b'{"error":"Acceso local requerido"}')
            origin=self.headers.get('Origin')
            if origin and origin not in {f'http://127.0.0.1:{self.server.server_port}',f'http://localhost:{self.server.server_port}'}:
                return self.send_body(403,'application/json',b'{"error":"Origen no permitido"}')
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=32768 or self.headers.get('Content-Type')!='application/json':raise ValueError('Petición JSON inválida')
                body=json.loads(self.rfile.read(length))
                if body.get('source') not in ('local','demo'):raise ValueError('Fuente requerida')
                router=local if body['source']=='local' else demo
                route=urlparse(self.path).path
                with lock:
                    if route.startswith('/api/cycle/') and body['source']!='local':raise ValueError('El replay usa su base histórica local')
                    if route in ('/api/paper-risk/initialize','/api/paper-risk/run-scenario'):
                        if body['source']!='local' or source!='local':raise ValueError('Servicio y fuente local requeridos')
                        if route.endswith('initialize'):
                            result=paper_risk.initialize()
                        else:
                            result=paper_risk.run(body['request_id'],body['scenario'])
                    elif route=='/api/finzon/refresh':
                        if body['source']!='local':raise ValueError('FinZon requiere contexto local')
                        result=finzon.start()
                    elif route in ('/api/campaigns/create','/api/campaigns/create-expanded'):
                        if body['source']!='local':raise ValueError('Campañas requieren fuente local')
                        cid=create_expanded(campaigns,body['title']) if route.endswith('create-expanded') else campaigns.create_current(body['title'])
                        result=campaigns.snapshot(cid)
                    elif route=='/api/budget/preview':
                        if body['source']!='local':raise ValueError('Fuente local requerida')
                        result=budget_preview(body['scenario'])
                    elif route=='/api/experiments/export':
                        if body['source']!='local':raise ValueError('Fuente local requerida')
                        return self.send_body(200,'application/zip',export_bundle(queue,body['id'],catalog,desk))
                    elif route.startswith('/api/research/'):
                        if body['source']!='local':raise ValueError('Source local required')
                        if route=='/api/research/submit':result=desk.submit(body['proposal'])
                        elif route=='/api/research/review':result=desk.review(body['id'],body['decision'],body['reason'])
                        elif route=='/api/research/auto':result=desk.set_auto(body['enabled'])
                        else:raise ValueError('Ruta de investigación desconocida')
                    elif route in ('/api/robustness/calculate','/api/robustness/promote'):
                        if body['source']!='local':raise ValueError('Fuente local requerida')
                        result=robust.calculate(body['id']) if route.endswith('calculate') else robust.promote(body['id'],body['reason'])
                    elif route=='/api/experiments/action':
                        if body['source']!='local':raise ValueError('Fuente local requerida')
                        result=queue.create() if body['action']=='create' else queue.control(body['action'])
                        if body['action'] in ('pause','cancel'):desk.set_auto(False)
                        elif body['action']=='start':desk.set_auto(True)
                    elif route=='/api/catalog/action':
                        if body['source']!='local':raise ValueError('Catálogo local requerido')
                        result=catalog.act(body['id'],body['action'],body['revision'],body['reason'],body['request_id'])
                    elif route=='/api/cycle/advance':
                        result=cycle.advance(body['steps'],body['request_id'])
                    elif route=='/api/cycle/kill':
                        result=cycle.kill(body['enabled'])
                    elif route=='/api/execution/kill':
                        result=router.set_kill(body['enabled'],body['request_id'])
                    elif route=='/api/execution/demo':
                        if router is not demo:raise ValueError('La demo requiere su base separada')
                        result=run_demo(demo,body['request_id'])
                    elif route in ('/api/execution/preview','/api/execution/open'):
                        if router is not local or research is None:raise ValueError('Usa la fuente local para órdenes del Council')
                        reports,_=research.build_reports()
                        result=local.preview(reports,body['order']) if route.endswith('preview') else local.open(reports,body['order'],body['request_id'])
                    elif route=='/api/execution/close':
                        result=router.close_group(body['group'],body['prices'],body['request_id'])
                    else:return self.send_body(404,'application/json',b'{"error":"Ruta desconocida"}')
                return self.send_body(200,'application/json',json.dumps(result,ensure_ascii=False,allow_nan=False).encode())
            except (ValueError,TypeError,KeyError) as exc:
                return self.send_body(400,'application/json',json.dumps({'error':str(exc)},ensure_ascii=False).encode())
            except Exception as exc:
                print('Execution error:',exc)
                return self.send_body(500,'application/json',b'{"error":"No se pudo completar la simulacion"}')

        def do_GET(self):
            if not self.valid_host():return self.send_body(403,'text/plain',b'Host denied')
            route = urlparse(self.path).path
            if route=='/api/paper-risk':
                try:
                    if source!='local':raise ValueError('Servicio local requerido')
                    result=paper_risk.snapshot()
                    return self.send_body(200,'application/json',json.dumps(result,ensure_ascii=False,allow_nan=False).encode())
                except Exception:
                    return self.send_body(503,'application/json',b'{"state":"UNAVAILABLE","execution_eligible":false,"live_orders_enabled":false}')
            ui = ui_response(route)
            if ui is not None:
                return self.send_body(*ui)
            if route=='/finzon':
                return self.send_body(200,'text/html',(ROOT/'finzon.html').read_bytes())
            if route=='/api/finzon':
                return self.send_body(200,'application/json',json.dumps(finzon.snapshot(),ensure_ascii=False,allow_nan=False).encode())
            if route=='/api/btc-capture':
                return self.send_body(200,'application/json',json.dumps(capture_status(path.parent/'current_btc/observations.db'),ensure_ascii=False,allow_nan=False).encode())
            if route=='/api/paper-readiness':
                return self.send_body(200,'application/json',json.dumps(assess_paper_readiness(path.parent/'current_btc'),ensure_ascii=False,allow_nan=False).encode())
            if route in ('/health', '/api/system', '/sistema'):
                info = {**self.server.identity,'btc_capture':capture_status(path.parent/'current_btc/observations.db')}
                data = render_status(info) if route == '/sistema' else json.dumps(info, ensure_ascii=False)
                return self.send_body(200, 'text/html' if route == '/sistema' else 'application/json', data.encode('utf-8'))
            if route in ('/validacion', '/api/temporal-validation'):
                try:
                    report=temporal_assess()
                    body=temporal_render(report) if route=='/validacion' else json.dumps(report,ensure_ascii=False,allow_nan=False)
                    return self.send_body(200,'text/html' if route=='/validacion' else 'application/json',body.encode('utf-8'))
                except (ValueError, OSError) as exc:
                    return self.send_body(400,'application/json',json.dumps({'error':str(exc)},ensure_ascii=False).encode('utf-8'))
            if route=='/api/campaigns':
                return self.send_body(200,'application/json',json.dumps(campaigns.snapshot(),ensure_ascii=False,allow_nan=False).encode('utf-8'))
            files = {'/interrupciones':('data/gap_diagnostic_v029/informe.html','text/html'),'/historico':('historico.html','text/html'),'/campanas':('campanas.html','text/html'),'/presupuesto':('presupuesto.html','text/html'),'/investigacion':('investigacion.html','text/html'),'/research_desk.js':('research_desk.js','text/javascript'),'/experimentos':('experimentos_v029.html','text/html'),'/experiments.js':('experiments_v022.js','text/javascript'),'/estrategias':('estrategias_v029.html','text/html'),'/catalog.js':('catalog_v020.js','text/javascript'),'/ciclo':('ciclo_v029.html','text/html'), '/cycle.js':('cycle.js','text/javascript'),'/panel':('panel_v016.html','text/html'), '/office_world.js':('office_world_v021.js','text/javascript'), '/office_world.css':('office_world.css','text/css'), '/vendor/three.module.js':('vendor/three.module.js','text/javascript'), '/vendor/three.core.js':('vendor/three.core.js','text/javascript'),'/execution.js':('execution.js','text/javascript'), '/execution.css':('execution.css','text/css'),'/oficina_v015.html': ('oficina_v015.html', 'text/html'), '/office_v015.js': ('office_v015.js', 'text/javascript'), '/': ('oficina_v031.html', 'text/html'), '/oficina_v012.html': ('oficina_v012.html', 'text/html'), '/oficina_v011.html': ('oficina_v011.html', 'text/html'), '/office.js': ('office.js', 'text/javascript'), '/office.css': ('office.css', 'text/css')}
            try:
                if route in files:
                    name, mime = files[route]
                    return self.send_body(200, mime, (ROOT / name).read_bytes())
                if route=='/api/research':
                    result=desk.snapshot();result['news']=news.snapshot();result['external_context']={'finzon':finzon.snapshot()}
                    return self.send_body(200,'application/json',json.dumps(result,ensure_ascii=False).encode())
                if route=='/api/robustness':
                    return self.send_body(200,'application/json',json.dumps(robust.snapshot(),ensure_ascii=False,allow_nan=False).encode())
                if route=='/api/experiments':
                    result=queue.snapshot()
                    return self.send_body(200,'application/json',json.dumps(result,ensure_ascii=False,allow_nan=False).encode())
                if route=='/api/catalog':
                    with lock:result=catalog.snapshot()
                    return self.send_body(200,'application/json',json.dumps(result,ensure_ascii=False,allow_nan=False).encode())
                if route=='/api/cycle':
                    with lock:result=cycle.snapshot()
                    return self.send_body(200,'application/json',json.dumps(result,ensure_ascii=False,allow_nan=False).encode())
                if route=='/api/execution':
                    with lock:
                        result={'local':local.snapshot(),'demo':demo.snapshot(),'csrf_token':token}
                    return self.send_body(200,'application/json',json.dumps(result,ensure_ascii=False).encode())
                if route=='/api/tradesyncer-plan':
                    result={key:TradesyncerPlan.export(router.config,router.source) for key,router in [('local',local),('demo',demo)]}
                    return self.send_body(200,'application/json',json.dumps(result,ensure_ascii=False).encode())
                lab_files={'/laboratorio':('informe.html','text/html'), '/api/lab':('resultados.json','application/json'), '/laboratorio/operaciones.csv':('operaciones.csv','text/csv')}
                if route in lab_files:
                    name,mime=lab_files[route]
                    lab_path=ROOT/'data/laboratorio'/name
                    if not lab_path.exists():
                        return self.send_body(404,'text/plain',b'Ejecuta lab_report.py para generar el laboratorio')
                    return self.send_body(200,mime,lab_path.read_bytes())
                if route in ('/api/state', '/api/memory'):
                    with lock:
                        if route == '/api/state':
                            research_state = None
                            if research:
                                reports, research_state = research.build_reports()
                            else:
                                reports = json.loads((ROOT / 'demo_reports.json').read_text(encoding='utf-8'))
                            state = app.build_state(reports)
                            state['execution'] = local.snapshot()
                            state['presentation'] = {'version': '0.31', 'source': 'LOCAL_RESEARCH' if research else 'DEMO_SYNTHETIC', 'market_connected': False, 'pnl': None}
                            if research_state:
                                state['research'] = research_state
                            lab_ok=False
                            try:
                                lab_data=json.loads((ROOT/'data/laboratorio/resultados.json').read_text(encoding='utf-8'))
                                lab_ok=lab_data.get('mode')=='PAPER_ONLY' and bool(lab_data.get('runs')) and lab_data.get('dataset',{}).get('candles',0)>0
                            except (OSError,ValueError,TypeError):
                                pass
                            state['office_world']=world_state(state,lab_available=lab_ok)
                            snap=cycle.snapshot()
                            state['replay_world']=replay_world(state['office_world'],snap,catalog.snapshot())
                            state['replay_events']=snap['events']
                            state['replay_time']=snap['market_time']
                            research_status=desk.snapshot()
                            for world in (state['office_world'],state['replay_world']):
                                world['rooms'].append({'id':'investigacion','label':'Investigación y Estudio','kind':'research','ready':True,'status':'equipped','requirement':'Dos puestos: noticias/estrategias y revisión social. Cripto, índices/futuros y acciones. Abrir /investigacion.','future_equipment':'Analista de investigación y revisor social; roles ilustrativos, búsqueda asistida y filtro de propuestas.','activation':'implemented_research_intake'})
                                for room in world['rooms']:
                                    if room['id']=='brokers':room.update(label='Traders reales · bloqueado',ready=False,requirement='Bróker, límites, validación adicional y autorización específica pendientes.')
                                    if room['id']=='consejo' and any(p.get('committee') for p in research_status['proposals']):room.update(ready=True,requirement='Comité por reglas con evidencia y revisión humana; no confirma fiabilidad futura.')
                                world['total_rooms']=len(world['rooms']);world['equipped_rooms']=sum(r['ready'] for r in world['rooms'])
                        else:
                            state = app.memory.snapshot()
                    return self.send_body(200, 'application/json', json.dumps(state, ensure_ascii=False).encode('utf-8'))
                self.send_body(404, 'text/plain', b'Not found')
            except Exception as exc:
                print('Error:', exc)
                self.send_body(500, 'application/json', b'{"error":"No se pudo cargar el estado"}')
        def send_body(self, code, mime, body):
            self.send_response(code)
            self.send_header('Content-Type', mime + '; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            self.wfile.write(body)
        def log_message(self, *_):
            pass
    class QueueServer(ThreadingHTTPServer):
        def server_close(self):
            if getattr(self,'finzon_context',None):self.finzon_context.close()
            if desk: desk.close()
            if news: news.close()
            if queue: queue.close()
            super().server_close()
    server=QueueServer(('127.0.0.1',port),Handler,bind_and_activate=bound_socket is None)
    if bound_socket is not None:
        server.socket.close()
        server.socket=bound_socket
        server.server_address=bound_socket.getsockname()
        server.server_port=server.server_address[1]
        server.server_name='localhost'
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        app = MrfreshV011(path)
        lock = threading.Lock()
        research = LocalResearch(input_dir or ROOT / 'entradas', path.parent / 'research') if source == 'local' else None
        config=json.loads(Path(accounts_path or ROOT/'accounts_paper.json').read_text(encoding='utf-8'))
        local=ExecutionRouter(ledger_path or path.parent/'execution_local.db',config,source='LOCAL_PAPER')
        demo=ExecutionRouter(path.parent/'execution_demo.db',demo_config(),source='DEMO_SYNTHETIC')
        cycle=PaperCycle(path.parent/'paper_cycle.db')
        catalog=Catalog(path.parent/'strategy_catalog.db')
        lab_path=ROOT/'data/laboratorio/resultados.json'
        if lab_path.exists():catalog.import_lab(json.loads(lab_path.read_text(encoding='utf-8')),hashlib.sha256((ROOT/'research_lab.py').read_bytes()).hexdigest())
        queue=ExperimentQueue(path.parent/'experiment_queue.db')
        robust=Robustness(queue,catalog)
        desk=ResearchDesk(path.parent/'research_desk.db',queue,robust,catalog)
        news=NewsContext(path.parent/'news_context.db')
        finzon=FinzonContext(path.parent/'finzon/context.json')
        server.finzon_context=finzon
        campaigns=Campaigns(path.parent/'campaigns.db')
        token=secrets.token_urlsafe(32)
        server.identity=identity(ROOT,port=server.server_port,source=source,db_path=path,workers=workers,network=research_network)
        if workers:
            queue.start_worker()
            desk.start()
        if research_network:news.start()
        return server
    except BaseException:
        server.server_close()
        raise


if __name__ == '__main__':
    from iniciar import main
    raise SystemExit(main())
