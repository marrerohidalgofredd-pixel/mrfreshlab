"""Explicit read-only routes for Claude's independently delivered interface."""
from pathlib import Path

UI_ROOT = Path(__file__).resolve().parent / 'ui_v040'
ASSETS = {
    'estado.html': 'text/html',
    'estado.css': 'text/css',
    'estado.js': 'text/javascript',
    'fixtures/system.demo.json': 'application/json',
    'fixtures/research.demo.json': 'application/json',
    'fixtures/finzon.demo.json': 'application/json',
}
ROUTES = {prefix + name: (name, mime)
          for prefix in ('/', '/estado/', '/ui_v040/')
          for name, mime in ASSETS.items()}
ROUTES.update({route: ('estado.html', 'text/html') for route in ('/estado', '/estado/')})


def response(route):
    """Return an HTTP response only for allowlisted paths; never list a directory."""
    if route not in ROUTES:
        return None
    name, mime = ROUTES[route]
    root = UI_ROOT.resolve()
    asset = (root / name).resolve()
    if root not in asset.parents:
        return 404, 'text/plain', b'Not found'
    try:
        return 200, mime, asset.read_bytes()
    except OSError:
        return 503, 'text/plain', 'Interfaz pendiente de integrar; usa /sistema.'.encode('utf-8')
