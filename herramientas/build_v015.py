from pathlib import Path
import json,sys
p=Path('Mrfresh_Trading_Floor_v0.15');sys.path.insert(0,str(p.resolve()))
from execution import demo_config
(p/'accounts_paper.json').write_text(json.dumps({'mode':'PAPER_ONLY','instruments':{},'accounts':[],'groups':[]},indent=2),encoding='utf-8')
(p/'accounts_example.json').write_text(json.dumps(demo_config(),indent=2),encoding='utf-8')
s=(p/'server_v014.py').read_text(encoding='utf-8').replace('v014','v015').replace('0.14','0.15')
s=s.replace('from research_bridge import LocalResearch','from research_bridge import LocalResearch\nfrom execution import ExecutionRouter, demo_config, run_demo\nimport secrets')
s=s.replace("input_dir=None):","input_dir=None, accounts_path=None, ledger_path=None):")
s=s.replace('    class Handler(BaseHTTPRequestHandler):', '''    config=json.loads(Path(accounts_path or ROOT/'accounts_paper.json').read_text(encoding='utf-8'))
    local=ExecutionRouter(ledger_path or path.parent/'execution_local.db',config,source='LOCAL_PAPER')
    demo=ExecutionRouter(path.parent/'execution_demo.db',demo_config(),source='DEMO_SYNTHETIC')
    token=secrets.token_urlsafe(32)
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
                    if route=='/api/execution/kill':
                        result=router.set_kill(body['enabled'],body['request_id'])
                    elif route=='/api/execution/demo':
                        if router is not demo:raise ValueError('La demo requiere su base separada')
                        result=run_demo(demo,'demo-v015')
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
''')
s=s.replace("            route = urlparse(self.path).path","            if not self.valid_host():return self.send_body(403,'text/plain',b'Host denied')\n            route = urlparse(self.path).path")
s=s.replace("            files = {","            files = {'/execution.js':('execution.js','text/javascript'), '/execution.css':('execution.css','text/css'),")
s=s.replace("                lab_files=", """                if route=='/api/execution':
                    with lock:
                        result={'local':local.snapshot(),'demo':demo.snapshot(),'csrf_token':token}
                    return self.send_body(200,'application/json',json.dumps(result,ensure_ascii=False).encode())
                lab_files=""")
s=s.replace("state['presentation'] =", "state['execution'] = local.snapshot()\n                            state['presentation'] =")
s=s.replace("    args = parser.parse_args()","    parser.add_argument('--accounts',type=Path)\n    parser.add_argument('--ledger',type=Path)\n    args = parser.parse_args()")
s=s.replace('input_dir=args.inputs)','input_dir=args.inputs,accounts_path=args.accounts,ledger_path=args.ledger)')
(p/'server_v015.py').write_text(s,encoding='utf-8')
s=(p/'oficina_v014.html').read_text(encoding='utf-8').replace('v014','v015').replace('0.14</b>','0.15</b>').replace('/ 0.14','/ 0.15').replace('v0.14 —','v0.15 —')
panel='''<section class="panel" id="executionPanel"><div class="eyebrow">V0.15 / EXECUTION & ACCOUNTS</div><h2>Cuentas y copia de operaciones</h2><p>Council → Riesgo → límites por cuenta → PAPER → líder y seguidoras.</p><p class="caption">Tradesyncer sin conectar. Simulación local de cuentas; no envía operaciones a brokers. Límites hipotéticos, sin certificación de reglas de fondeo.</p><div class="exec-controls"><label>Entorno <select id="execSource"><option value="local">Proyecto · PAPER local</option><option value="demo">Demostración sintética</option></select></label><button id="execDemo" hidden>Probar ciclo líder → seguidoras</button><button id="execKill">Activar bloqueo</button></div><p id="execStatus" role="status">Cargando cuentas…</p><p id="execValuation" class="caption"></p><div id="execAccounts" class="grid three"></div><h3>Grupos de copia</h3><div id="execGroups"></div><details><summary>Historial de ejecución PAPER</summary><div id="execEvents" class="scroll"></div></details></section>'''
s=s.replace('<section class="panel"><div class="eyebrow">NUEVO',panel+'<section class="panel"><div class="eyebrow">NUEVO')
s=s.replace('Sin motor de cartera o ejecuciones. Una intención PAPER no representa una operación.','Los saldos de simulación se muestran en Cuentas. Una intención del Council no representa una operación ejecutada.')
s=s.replace('</head>','<link rel="stylesheet" href="/execution.css"></head>').replace('</body>','<script src="/execution.js"></script></body>')
(p/'oficina_v015.html').write_text(s,encoding='utf-8')
(p/'office_v015.js').write_text((p/'office_v014.js').read_text(encoding='utf-8').replace('v014','v015'),encoding='utf-8')
(p/'ABRIR_MRFRESH_V015.bat').write_text((p/'ABRIR_MRFRESH_V014.bat').read_text().replace('server_v014','server_v015'),encoding='utf-8')
(p/'VERSION.json').write_text(json.dumps({'version':'0.15','name':'Mrfresh Trading Floor — Execution & Accounts','mode':'PAPER_ONLY','released':'2026-09-29'},ensure_ascii=False),encoding='utf-8')
