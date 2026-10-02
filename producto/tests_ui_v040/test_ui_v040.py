"""Pruebas de producto/ui_v040. No tocan backend, bases ni datos reales.

- Estaticas: siempre se ejecutan (solo Python estandar).
- De navegador: usan Playwright y Chromium; se omiten si no estan instalados.
  Levantan un servidor local falso con las rutas del contrato LECTURAS_V040 y datos DEMO.

Ejecutar desde producto/:  python -m unittest discover -s tests_ui_v040 -v
"""
import json, re, threading, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

UI = Path(__file__).resolve().parents[1] / 'ui_v040'
FIX = UI / 'fixtures'


def fixture(name):
    return json.loads((FIX / f'{name}.demo.json').read_text(encoding='utf-8'))


def luminance(hex_color):
    channels = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


class StaticTests(unittest.TestCase):
    def test_fixtures_are_valid_and_labeled_demo(self):
        for name in ('system', 'research', 'finzon'):
            data = fixture(name)
            self.assertEqual(data['_fixture']['label'], 'DEMO', name)
        self.assertIs(fixture('system')['live_orders_enabled'], False)
        self.assertIs(fixture('finzon')['live_orders_enabled'], False)

    def test_no_unsafe_dom_or_remote_resources(self):
        for path in UI.glob('*.js'):
            code = path.read_text(encoding='utf-8')
            for forbidden in ('innerHTML', 'outerHTML', 'insertAdjacentHTML', 'document.write', 'eval(', 'new Function', 'localStorage', 'sessionStorage'):
                self.assertNotIn(forbidden, code, f'{path.name} usa {forbidden}')
        for path in list(UI.glob('*.html')) + list(UI.glob('*.css')):
            self.assertIsNone(re.search(r'(?:src|href|url\()\s*=?\s*[\'"]?https?://', path.read_text(encoding='utf-8')), f'{path.name} carga recursos externos')

    def test_ui_is_read_only(self):
        code = (UI / 'estado.js').read_text(encoding='utf-8')
        self.assertNotRegex(code, r"method\s*:\s*['\"](POST|PUT|PATCH|DELETE)", 'La vista no debe enviar peticiones que cambien estado')
        self.assertNotIn('X-MRFRESH-Token', code)
        self.assertNotIn('csrf', code.lower())

    def test_page_structure_and_accessibility_basics(self):
        html = (UI / 'estado.html').read_text(encoding='utf-8')
        self.assertIn('<html lang="es">', html)
        self.assertIn('name="viewport"', html)
        self.assertEqual(html.count('<h1>'), 1)
        self.assertIn('<main', html)
        self.assertIn('class="skip"', html)
        self.assertNotRegex(html, r'<script(?![^>]*\bsrc=)[^>]*>', 'Sin scripts incrustados')
        css = (UI / 'estado.css').read_text(encoding='utf-8')
        self.assertIn(':focus-visible', css)
        self.assertIn('prefers-reduced-motion', css)

    def test_text_contrast_meets_wcag_aa(self):
        css = (UI / 'estado.css').read_text(encoding='utf-8')
        var = lambda n: re.search(r'--' + n + r':(#[0-9a-fA-F]{6})', css).group(1)
        for fg in ('text', 'muted', 'ok', 'warn', 'danger', 'ctx', 'demo'):
            for bg in ('bg', 'panel'):
                self.assertGreaterEqual(contrast(var(fg), var(bg)), 4.5, f'{fg} sobre {bg}')


try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover
    sync_playwright = None


class FakeService:
    """Servidor local con /api/* controlable y los archivos de ui_v040."""
    def __init__(self):
        self.routes = {}
        owner = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                path = self.path.split('?')[0]
                if path.startswith('/api/'):
                    status, body = owner.routes.get(path, (404, {'error': 'no existe'}))
                    return self.send(status, json.dumps(body).encode(), 'application/json')
                if path in ('/', '/estado'):
                    path = '/estado.html'
                file = (UI / path.lstrip('/')).resolve()
                if UI.resolve() not in file.parents or not file.is_file():
                    return self.send(404, b'', 'text/plain')
                kind = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json'}.get(file.suffix, 'text/plain')
                self.send(200, file.read_bytes(), kind + '; charset=utf-8')

            def send(self, status, body, kind):
                self.send_response(status)
                self.send_header('Content-Type', kind)
                self.send_header('Content-Length', str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.url = f'http://127.0.0.1:{self.server.server_port}'
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


@unittest.skipIf(sync_playwright is None, 'Playwright no instalado: se omiten las pruebas de navegador')
class BrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.service = FakeService()
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.service.close()

    def open(self, query='', width=1280, routes=None):
        self.service.routes = routes if routes is not None else {}
        context = self.browser.new_context(viewport={'width': width, 'height': 900})
        self.addCleanup(context.close)
        page = context.new_page()
        self.problems, self.dialogs = [], []
        page.on('console', lambda m: self.problems.append(m.text) if m.type == 'error' else None)
        page.on('pageerror', lambda e: self.problems.append(str(e)))
        page.on('dialog', lambda d: (self.dialogs.append(d.message), d.dismiss()))
        page.goto(self.service.url + '/estado.html' + query)
        return page

    def live_routes(self):
        research = {k: v for k, v in fixture('research').items() if k != '_fixture'}
        system = {k: v for k, v in fixture('system').items() if k != '_fixture'}
        return {'/api/system': (200, system), '/api/research': (200, research)}

    def test_demo_mode_is_clearly_labeled_and_clean(self):
        page = self.open('?fuente=demo')
        page.wait_for_selector('#proposals article')
        banner = page.inner_text('#banner')
        self.assertIn('demostración', banner)
        self.assertEqual(page.locator('#proposals article').count(), 9)
        self.assertEqual(page.locator('#proposals .tag.t-demo').count(), 9)
        self.assertEqual(self.problems, [])
        self.assertNotIn('null', page.inner_text('main').split())

    def test_hostile_content_is_text_not_code(self):
        page = self.open('?fuente=demo')
        page.wait_for_selector('#proposals article')
        page.wait_for_timeout(300)
        self.assertEqual(self.dialogs, [])
        self.assertEqual(page.locator('#proposals img, #proposals script, #proposals b, #finzon script').count(), 0)
        self.assertIn('<img src=x onerror=alert(1)>', page.inner_text('#proposals'))
        self.assertEqual(page.locator('a[href^="javascript:"]').count(), 0)
        self.assertIn('enlace no válido', page.inner_text('#proposals'))

    def test_missing_fields_show_not_available_never_zero(self):
        page = self.open('?fuente=demo')
        page.wait_for_selector('#proposals article')
        inbox = page.locator('#proposals article', has_text='Propuesta en bandeja sin revisar')
        text = inbox.inner_text()
        self.assertIn('No disponible', text)
        self.assertIn('En bandeja', text)
        self.assertNotIn('Aprobada', text)
        self.assertIn('Hora de la fuente: No disponible', page.inner_text('#finzon'))

    def test_live_mode_without_finzon_endpoint(self):
        page = self.open('', routes=self.live_routes())
        page.wait_for_selector('#proposals article')
        self.assertTrue(page.locator('#banner').is_hidden())
        self.assertIn('Bloqueado', page.inner_text('#gate-state'))
        self.assertIn('aún no publica /api/finzon', page.inner_text('#finzon'))
        self.assertEqual(page.locator('.tag.t-demo').count(), 0)
        # El 404 de /api/finzon es esperado (extension aun no publicada); cualquier otro error no lo es.
        self.assertEqual([m for m in self.problems if 'status of 404' not in m], [])

    def test_finzon_inside_research_is_accepted(self):
        routes = self.live_routes()
        finzon = {k: v for k, v in fixture('finzon').items() if k != '_fixture'}
        routes['/api/research'][1]['external_context'] = {'finzon': finzon}
        page = self.open('', routes=routes)
        page.wait_for_selector('#finzon article')
        self.assertIn('Solo contexto externo', page.inner_text('#finzon'))

    def test_service_down_shows_error_and_demo_link(self):
        page = self.open('', routes={})
        page.wait_for_selector('#banner:not([hidden])')
        self.assertIn('No se pudo leer el servicio', page.inner_text('#banner'))
        self.assertIn('No se puede confirmar el bloqueo', page.inner_text('#gate-state'))
        self.assertNotIn('Desactivadas', page.inner_text('#service'))

    def test_live_orders_enabled_is_loud(self):
        routes = self.live_routes()
        routes['/api/system'][1]['live_orders_enabled'] = True
        page = self.open('', routes=routes)
        page.wait_for_selector('#proposals article')
        self.assertIn('Atención', page.inner_text('#gate-state'))
        self.assertIn('open', page.get_attribute('#gate-section', 'class'))

    def test_keeps_last_data_when_service_drops(self):
        page = self.open('', routes=self.live_routes())
        page.wait_for_selector('#proposals article')
        self.service.routes = {}
        page.click('#refresh')
        page.wait_for_selector('#banner:not([hidden])')
        self.assertIn('no es el estado actual', page.inner_text('#banner'))
        self.assertEqual(page.locator('#proposals article').count(), 9)

    def test_filter_buttons_work_by_keyboard_and_keep_focus(self):
        page = self.open('?fuente=demo')
        page.wait_for_selector('#filters button')
        page.focus('#filters button:nth-child(2)')
        label = page.inner_text('#filters button:nth-child(2)')
        page.keyboard.press('Enter')
        page.wait_for_timeout(100)
        self.assertEqual(page.locator('#proposals article').count(), 1)
        self.assertEqual(page.evaluate('document.activeElement.textContent'), label)
        self.assertEqual(page.get_attribute('#filters button:nth-child(2)', 'aria-pressed'), 'true')

    def test_no_horizontal_scroll_on_phone_and_tap_targets(self):
        for width in (320, 375, 768):
            page = self.open('?fuente=demo', width=width)
            page.wait_for_selector('#proposals article')
            overflow = page.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth')
            self.assertLessEqual(overflow, 0, f'desborde horizontal a {width}px')
            small = page.evaluate('[...document.querySelectorAll("button")].filter(b => b.getBoundingClientRect().height < 44).length')
            self.assertEqual(small, 0, f'botones menores de 44 px a {width}px')

    def test_keyboard_reaches_skip_link_first(self):
        page = self.open('?fuente=demo')
        page.keyboard.press('Tab')
        self.assertEqual(page.evaluate('document.activeElement.className'), 'skip')


if __name__ == '__main__':
    unittest.main()
