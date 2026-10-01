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

ROOT = Path(__file__).resolve().parent

def make_server(port=8765, db_path=None, *, source='local', input_dir=None):
    if source not in ('local', 'demo'):
        raise ValueError('Fuente desconocida')
    path = Path(db_path) if db_path else ROOT / 'data' / ('local_memory.db' if source == 'local' else 'demo_memory.db')
    path.parent.mkdir(parents=True, exist_ok=True)
    app = MrfreshV011(path)
    lock = threading.Lock()
    research = LocalResearch(input_dir or ROOT / 'entradas', path.parent / 'research') if source == 'local' else None
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            route = urlparse(self.path).path
            files = {'/oficina_v014.html': ('oficina_v014.html', 'text/html'), '/office_v014.js': ('office_v014.js', 'text/javascript'), '/': ('oficina_v014.html', 'text/html'), '/oficina_v012.html': ('oficina_v012.html', 'text/html'), '/oficina_v011.html': ('oficina_v011.html', 'text/html'), '/office.js': ('office.js', 'text/javascript'), '/office.css': ('office.css', 'text/css')}
            try:
                if route in files:
                    name, mime = files[route]
                    return self.send_body(200, mime, (ROOT / name).read_bytes())
                lab_files={'/laboratorio':('informe.html','text/html'), '/api/lab':('resultados.json','application/json'), '/laboratorio/operaciones.csv':('operaciones.csv','text/csv')}
                if route in lab_files:
                    name,mime=lab_files[route]
                    lab_path=ROOT/'data/laboratorio'/name
                    if not lab_path.exists():
                        return self.send_body(404,'text/plain',b'Ejecuta lab_report.py para generar el laboratorio')
                    return self.send_body(200,mime,lab_path.read_bytes())
                if route == '/health':
                    return self.send_body(200, 'application/json', b'{"version":"0.14","mode":"PAPER_ONLY"}')
                if route in ('/api/state', '/api/memory'):
                    with lock:
                        if route == '/api/state':
                            research_state = None
                            if research:
                                reports, research_state = research.build_reports()
                            else:
                                reports = json.loads((ROOT / 'demo_reports.json').read_text(encoding='utf-8'))
                            state = app.build_state(reports)
                            state['presentation'] = {'version': '0.14', 'source': 'LOCAL_RESEARCH' if research else 'DEMO_SYNTHETIC', 'market_connected': False, 'pnl': None}
                            if research_state:
                                state['research'] = research_state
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
    return ThreadingHTTPServer(('127.0.0.1', port), Handler)

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--open', action='store_true')
    parser.add_argument('--source', choices=('local', 'demo'), default='local')
    parser.add_argument('--inputs', type=Path)
    args = parser.parse_args()
    try:
        server = make_server(args.port, source=args.source, input_dir=args.inputs)
    except OSError as exc:
        raise SystemExit(f'No se puede abrir el puerto {args.port}. Cierra otra instancia o usa --port 8766. {exc}')
    url = f'http://127.0.0.1:{server.server_port}'
    print(f'Mrfresh v0.14 - Living Trading Office\n{url}\nPAPER_ONLY | Fuente: {args.source}. Ctrl+C para cerrar.')
    if args.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
