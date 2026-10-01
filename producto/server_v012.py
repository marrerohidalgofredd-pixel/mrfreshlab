"""Living Office: additive presentation server; the v0.11 engine is unchanged."""
from __future__ import annotations
import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from integration_v010_to_v011 import MrfreshV011

ROOT = Path(__file__).resolve().parent

def make_server(port=8765, db_path=None):
    path = Path(db_path) if db_path else ROOT / 'data' / 'demo_memory.db'
    path.parent.mkdir(parents=True, exist_ok=True)
    app = MrfreshV011(path)
    lock = threading.Lock()
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            route = urlparse(self.path).path
            files = {'/': ('oficina_v012.html', 'text/html'), '/oficina_v012.html': ('oficina_v012.html', 'text/html'), '/oficina_v011.html': ('oficina_v011.html', 'text/html'), '/office.js': ('office.js', 'text/javascript'), '/office.css': ('office.css', 'text/css')}
            try:
                if route in files:
                    name, mime = files[route]
                    return self.send_body(200, mime, (ROOT / name).read_bytes())
                if route == '/health':
                    return self.send_body(200, 'application/json', b'{"version":"0.12","mode":"PAPER_ONLY"}')
                if route in ('/api/state', '/api/memory'):
                    with lock:
                        if route == '/api/state':
                            reports = json.loads((ROOT / 'demo_reports.json').read_text(encoding='utf-8'))
                            state = app.build_state(reports)
                            state['presentation'] = {'version': '0.12', 'source': 'DEMO_SYNTHETIC', 'market_connected': False, 'pnl': None}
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
    args = parser.parse_args()
    try:
        server = make_server(args.port)
    except OSError as exc:
        raise SystemExit(f'No se puede abrir el puerto {args.port}. Cierra otra instancia o usa --port 8766. {exc}')
    url = f'http://127.0.0.1:{server.server_port}'
    print(f'Mrfresh v0.12 - Living Trading Office\n{url}\nPAPER_ONLY | Datos sinteticos. Ctrl+C para cerrar.')
    if args.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
