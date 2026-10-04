"""Pruebas de producto/ui_v040. No tocan backend, bases ni datos reales.

- Estaticas: siempre se ejecutan (solo Python estandar).
- De navegador: usan Playwright y Chromium; se omiten si no estan instalados.
  Levantan un servidor local falso con las rutas del contrato LECTURAS_V040 y datos DEMO.

Accesibilidad: ademas de las comprobaciones propias, si existe axe-core (variable de entorno AXE_CORE_PATH
apuntando a axe.min.js, por ejemplo node_modules/axe-core/axe.min.js tras `npm i axe-core`) se ejecuta
una auditoria WCAG 2.2 AA + buenas practicas sobre lista, detalle, movil y estados de error; si no, se omite.

Ejecutar desde producto/:  python -m unittest discover -s tests_ui_v040 -v
"""
import json, os, re, threading, unittest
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

    def test_a11y_static_hooks(self):
        html = (UI / 'estado.html').read_text(encoding='utf-8')
        self.assertRegex(html, r'<main[^>]*tabindex="-1"')          # el enlace de salto debe poder mover el foco
        self.assertIn('id="alert"', html)
        self.assertIn('role="alert"', html)
        css = (UI / 'estado.css').read_text(encoding='utf-8')
        self.assertNotRegex(css, r'opacity\s*:\s*0?\.\d', 'La opacidad reduce el contraste del texto')
        self.assertIn('.sr{', css)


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
        self.assertEqual(page.locator('#proposals article').count(), 10)
        self.assertEqual(page.locator('#proposals .tag.t-demo').count(), 10)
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
        self.assertEqual(page.locator('#proposals article').count(), 10)

    def test_filter_buttons_work_by_keyboard_and_keep_focus(self):
        page = self.open('?fuente=demo')
        page.wait_for_selector('#filters button')
        page.focus('#filters button:nth-child(2)')
        label = page.inner_text('#filters button:nth-child(2)')
        page.keyboard.press('Enter')
        page.wait_for_timeout(100)
        self.assertEqual(page.locator('#proposals article').count(), 2)  # INBOX: la de bandeja y la que no trae id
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

    # ---- vista de detalle -------------------------------------------------------------------
    def detail(self, pid, query='?fuente=demo', width=1280, routes=None):
        page = self.open(query + '#propuesta=' + pid, width=width, routes=routes)
        page.wait_for_selector('#detail-view:not([hidden]) #detail-title')
        return page

    def test_detail_opens_from_card_with_focus_title_and_meaning(self):
        page = self.open('?fuente=demo')
        page.wait_for_selector('#proposals article')
        page.click('a.detail-link[data-pid="demo-04"]')
        page.wait_for_selector('#detail-view:not([hidden])')
        self.assertTrue(page.locator('#list-view').is_hidden())
        self.assertEqual(page.evaluate('document.activeElement.id'), 'detail-title')
        text = page.inner_text('#detail-view')
        for expected in ('Combinación de tendencia y ruptura', 'Qué significa este estado', 'No demuestra que vaya a funcionar',
                         '2 a favor, 1 en contra', 'abrir el catálogo', 'no autoriza a operar', 'Faltan 90 días'):
            self.assertIn(expected, text)
        self.assertIn('Detalle de propuesta', page.title())
        self.assertEqual(self.problems, [])

    def test_back_returns_to_list_and_restores_focus_to_opener(self):
        page = self.open('?fuente=demo')
        page.wait_for_selector('#proposals article')
        page.click('a.detail-link[data-pid="demo-01"]')
        page.wait_for_selector('#detail-view:not([hidden])')
        page.click('#detail-view a.back')
        page.wait_for_selector('#list-view:not([hidden])')
        self.assertEqual(page.evaluate('document.activeElement.getAttribute("data-pid")'), 'demo-01')
        self.assertTrue(page.locator('#detail-view').is_hidden())
        page.go_back()
        page.wait_for_selector('#detail-view:not([hidden])')  # el boton Atras del navegador funciona

    def test_deep_link_and_unknown_id(self):
        page = self.detail('demo-02')
        self.assertIn('Faltan datos del mercado', page.inner_text('#detail-view'))
        page = self.detail('no-existe')
        self.assertIn('Propuesta no encontrada', page.inner_text('#detail-view'))
        self.assertIn('Volver a la lista', page.inner_text('#detail-view'))
        page = self.detail('%E0%A4%A')  # codificacion rota: no debe romper la pagina
        self.assertIn('Propuesta no encontrada', page.inner_text('#detail-view'))
        self.assertEqual(self.problems, [])

    def test_detail_hostile_id_and_title_are_text(self):
        from urllib.parse import quote
        page = self.detail(quote('demo-09<b>&"x', safe=''))
        page.wait_for_timeout(200)
        self.assertEqual(self.dialogs, [])
        self.assertEqual(page.locator('#detail-view img, #detail-view script, #detail-view b').count(), 0)
        text = page.inner_text('#detail-view')
        self.assertIn('<img src=x onerror=alert(1)>', text)
        self.assertIn('<script>alert', text)
        self.assertIn('Enlace no válido', text)
        self.assertEqual(page.locator('#detail-view a[href^="javascript:"]').count(), 0)

    def test_detail_missing_fields_are_not_available(self):
        page = self.detail('demo-08')
        text = page.inner_text('#detail-view')
        self.assertIn('No disponible', text)
        self.assertIn('Sin votos registrados', text)
        self.assertIn('No está aprobada ni probada', text)
        self.assertNotIn('Otros campos enviados', text)

    def test_detail_extra_fields_shown_as_text(self):
        page = self.detail('demo-04')
        self.assertIn('Otros campos enviados por el servicio', page.inner_text('#detail-view'))
        page.click('#detail-view summary')
        self.assertIn('Campo adicional de ejemplo', page.inner_text('#detail-view pre'))

    def test_card_without_id_has_no_detail_link(self):
        page = self.open('?fuente=demo')
        page.wait_for_selector('#proposals article')
        card = page.locator('#proposals article', has_text='Propuesta sin identificador')
        self.assertIn('no trae identificador', card.inner_text())
        self.assertEqual(card.locator('a.detail-link').count(), 0)

    def test_detail_flow_marks_current_step_and_terminal_states(self):
        page = self.detail('demo-01')
        current = page.locator('#detail-view li[aria-current="step"]')
        self.assertEqual(current.count(), 1)
        self.assertIn('(actual)', current.inner_text())
        page = self.detail('demo-05')  # REJECTED: fuera del recorrido
        self.assertEqual(page.locator('#detail-view li[aria-current="step"]').count(), 0)
        self.assertIn('Fuera del recorrido', page.inner_text('#detail-view'))

    def test_detail_has_no_horizontal_scroll_on_phone(self):
        for width in (320, 375):
            page = self.detail('demo-04', width=width)
            overflow = page.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth')
            self.assertLessEqual(overflow, 0, f'desborde horizontal a {width}px')

    def test_detail_updates_on_refresh_and_survives_service_drop(self):
        routes = self.live_routes()
        page = self.detail('demo-01', query='', routes=routes)
        self.assertIn('Pruebas PAPER', page.inner_text('#detail-view'))
        for item in routes['/api/research'][1]['proposals']:
            if item.get('id') == 'demo-01':
                item['state'] = 'COMMITTEE_REVIEW'
        page.click('#refresh')
        page.wait_for_function('document.querySelector("#detail-view").innerText.includes("espera la revisión de una persona")')
        self.service.routes = {}
        page.click('#refresh')
        page.wait_for_selector('#banner:not([hidden])')
        self.assertIn('espera la revisión de una persona', page.inner_text('#detail-view'))

    def test_detail_view_is_reachable_by_keyboard_only(self):
        page = self.open('?fuente=demo')
        page.wait_for_selector('#proposals article')
        page.focus('a.detail-link[data-pid="demo-03"]')
        page.keyboard.press('Enter')
        page.wait_for_selector('#detail-view:not([hidden])')
        self.assertEqual(page.evaluate('document.activeElement.id'), 'detail-title')
    # ---- regresiones de la revision de Codex (0edd6d4): P1 bloqueo con lectura anterior, P2 respaldo de Finzon ---
    def refresh(self, page):
        page.click('#refresh')
        page.wait_for_timeout(350)

    def test_p1_last_reading_is_not_a_current_confirmation(self):
        routes = self.live_routes()
        page = self.open('', routes=routes)
        page.wait_for_selector('#proposals article')
        self.assertTrue(page.inner_text('#gate-state').startswith('Bloqueado.'))
        self.assertNotIn('unknown', page.get_attribute('#gate-section', 'class'))
        routes['/api/system'] = (503, {})                    # system cae, research sigue bien
        self.refresh(page)
        gate = page.inner_text('#gate-state')
        self.assertFalse(gate.startswith('Bloqueado.'), gate)
        self.assertIn('No se puede confirmar ahora el bloqueo', gate)
        self.assertIn('última lectura', gate)
        self.assertIn('no es una confirmación actual', gate)
        self.assertIn('unknown', page.get_attribute('#gate-section', 'class'))
        self.assertIn('no responde ahora', page.inner_text('#service'))
        routes['/api/system'] = self.live_routes()['/api/system']   # recupera
        self.refresh(page)
        self.assertTrue(page.inner_text('#gate-state').startswith('Bloqueado.'))
        self.assertNotIn('unknown', page.get_attribute('#gate-section', 'class'))

    def test_p1_total_disconnect_after_a_good_reading(self):
        routes = self.live_routes()
        page = self.open('', routes=routes)
        page.wait_for_selector('#proposals article')
        self.service.routes = {}
        self.refresh(page)
        page.wait_for_selector('#banner:not([hidden])')
        gate = page.inner_text('#gate-state')
        self.assertFalse(gate.startswith('Bloqueado.'), gate)
        self.assertIn('No se puede confirmar ahora el bloqueo', gate)
        self.assertEqual(page.locator('#proposals article').count(), 10)   # la lista anterior se conserva, con aviso

    def test_p1_last_known_enabled_stays_an_alert_when_service_drops(self):
        routes = self.live_routes()
        routes['/api/system'][1]['live_orders_enabled'] = True
        page = self.open('', routes=routes)
        page.wait_for_selector('#proposals article')
        routes['/api/system'] = (503, {})
        self.refresh(page)
        gate = page.inner_text('#gate-state')
        self.assertIn('ACTIVADAS', gate)
        self.assertIn('No se puede confirmar ahora', gate)
        self.assertIn('open', page.get_attribute('#gate-section', 'class'))

    def finzon_routes(self, status):
        routes = self.live_routes()
        routes['/api/research'][1]['external_context'] = {'finzon': {'status': status, 'running': False, 'mode': 'EXTERNAL_CONTEXT_ONLY', 'live_orders_enabled': False, 'records': {}}}
        return routes

    def test_p2_finzon_fallback_follows_every_research_refresh(self):
        routes = self.finzon_routes('FIRST')                      # /api/finzon responde 404
        page = self.open('', routes=routes)
        page.wait_for_selector('#finzon dl')
        self.assertIn('FIRST', page.inner_text('#finzon'))
        self.assertIn('dentro de /api/research', page.inner_text('#service'))
        routes['/api/research'] = self.finzon_routes('SECOND')['/api/research']
        self.refresh(page)
        self.assertIn('SECOND', page.inner_text('#finzon'))
        self.assertNotIn('FIRST', page.inner_text('#finzon'))
        routes['/api/research'] = self.finzon_routes('THIRD')['/api/research']
        self.refresh(page)
        self.assertIn('THIRD', page.inner_text('#finzon'))

    def test_p2_stale_research_copy_is_never_shown_as_a_current_reading(self):
        routes = self.finzon_routes('FIRST')
        page = self.open('', routes=routes)
        page.wait_for_selector('#finzon dl')
        routes['/api/research'] = (503, {})                       # caen research y finzon a la vez
        self.refresh(page)
        text = page.inner_text('#finzon')
        self.assertIn('FIRST', text)                              # se conserva la ultima copia...
        self.assertIn('No hay una lectura actual de Finzon', text)   # ...pero etiquetada como no actual
        status = page.locator('#service tr', has_text='/api/finzon').inner_text()
        self.assertNotIn('Correcta', status)
        routes['/api/research'] = self.finzon_routes('SECOND')['/api/research']   # recuperacion
        self.refresh(page)
        self.assertIn('SECOND', page.inner_text('#finzon'))
        self.assertNotIn('No hay una lectura actual', page.inner_text('#finzon'))

    def test_p2_direct_finzon_endpoint_wins_when_it_appears(self):
        routes = self.finzon_routes('FROM_RESEARCH')
        page = self.open('', routes=routes)
        page.wait_for_selector('#finzon dl')
        routes['/api/finzon'] = (200, {'status': 'DIRECT', 'running': False, 'mode': 'EXTERNAL_CONTEXT_ONLY', 'live_orders_enabled': False, 'records': {}})
        self.refresh(page)
        self.assertIn('DIRECT', page.inner_text('#finzon'))
        self.assertNotIn('dentro de /api/research', page.locator('#service tr', has_text='/api/finzon').inner_text())

    def test_detail_says_when_it_shows_an_older_reading(self):
        routes = self.live_routes()
        page = self.detail('demo-01', query='', routes=routes)
        routes['/api/research'] = (503, {})
        self.refresh(page)
        self.assertIn('última lectura correcta', page.inner_text('#detail-view'))


    # ---- accesibilidad ----------------------------------------------------------------------
    READY = '#list-view:not([hidden]) #proposals article, #detail-view:not([hidden]) #detail-title'
    VIEWS = (('lista', '?fuente=demo'), ('detalle', '?fuente=demo#propuesta=demo-04'), ('sin-detalle', '?fuente=demo#propuesta=zzz'))

    def test_heading_levels_never_skip(self):
        for name, query in self.VIEWS:
            page = self.open(query)
            page.wait_for_selector(self.READY)
            levels = page.evaluate('[...document.querySelectorAll("h1,h2,h3,h4,h5,h6")].filter(h => h.offsetParent !== null).map(h => +h.tagName[1])')
            self.assertEqual(levels[0], 1, name)
            for before, after in zip(levels, levels[1:]):
                self.assertLessEqual(after, before + 1, f'{name}: salto de h{before} a h{after}')

    def test_pointer_targets_are_at_least_24px(self):
        for width in (375, 1280):
            for name, query in self.VIEWS[:2]:
                page = self.open(query, width=width)
                page.wait_for_selector(self.READY)
                small = page.evaluate("""[...document.querySelectorAll('a[href],button,summary')]
                    .filter(e => e.offsetParent !== null && e.getBoundingClientRect().height < 24)
                    .map(e => e.textContent.trim().slice(0, 40))""")
                self.assertEqual(small, [], f'{name} a {width}px')

    def test_text_spacing_override_does_not_break_layout(self):
        page = self.open('?fuente=demo', width=375)
        page.wait_for_selector('#proposals article')
        page.add_style_tag(content='*{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important}p{margin-bottom:2em!important}')
        page.wait_for_timeout(150)
        self.assertLessEqual(page.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth'), 0)
        clipped = page.evaluate("""[...document.querySelectorAll('button,.tag,.tile,.card')]
            .filter(e => e.scrollHeight > e.clientHeight + 1 && getComputedStyle(e).overflow !== 'visible').length""")
        self.assertEqual(clipped, 0)

    def test_reflow_at_200_and_400_percent_zoom(self):
        for width in (640, 320):
            for name, query in self.VIEWS[:2]:
                page = self.open(query, width=width)
                page.wait_for_selector(self.READY)
                self.assertLessEqual(page.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth'), 0, f'{name} a {width}px')

    def test_forced_colors_keeps_content_and_focus_visible(self):
        context = self.browser.new_context(viewport={'width': 1280, 'height': 900}, forced_colors='active')
        self.addCleanup(context.close)
        page = context.new_page()
        self.service.routes = {}
        page.goto(self.service.url + '/estado.html?fuente=demo#propuesta=demo-01')
        page.wait_for_selector('#detail-title')
        self.assertIn('(actual)', page.inner_text('#detail-view'))          # el paso actual no depende solo del color
        self.assertIn('Demo', page.inner_text('#detail-view'))
        page.keyboard.press('Tab')
        self.assertNotEqual(page.evaluate('getComputedStyle(document.activeElement).outlineStyle'), 'none')

    def test_no_element_is_dimmed_with_opacity(self):
        page = self.open('?fuente=demo')
        page.wait_for_selector('#proposals article')
        self.assertEqual(page.evaluate("[...document.querySelectorAll('body *')].filter(e => getComputedStyle(e).opacity !== '1').length"), 0)

    def test_skip_link_moves_focus_to_main(self):
        page = self.open('?fuente=demo')
        page.wait_for_selector('#proposals article')
        page.keyboard.press('Tab')
        page.keyboard.press('Enter')
        self.assertEqual(page.evaluate('document.activeElement.id'), 'principal')

    def test_every_table_has_a_caption_and_header_cells(self):
        for name, query in self.VIEWS[:2]:
            page = self.open(query)
            page.wait_for_selector(self.READY)
            report = page.evaluate("""[...document.querySelectorAll('table')].filter(t => t.offsetParent !== null)
                .map(t => [!!t.querySelector('caption'), t.querySelectorAll('th').length > 0])""")
            self.assertTrue(report, name)
            self.assertTrue(all(a and b for a, b in report), f'{name}: {report}')

    def test_real_orders_enabled_triggers_alert_region_once(self):
        routes = self.live_routes()
        routes['/api/system'][1]['live_orders_enabled'] = True
        page = self.open('', routes=routes)
        page.wait_for_selector('#proposals article')
        self.assertIn('órdenes reales activadas', page.inner_text('#alert'))
        page.click('#refresh')
        page.wait_for_timeout(300)
        self.assertIn('órdenes reales activadas', page.inner_text('#alert'))
        routes['/api/system'][1]['live_orders_enabled'] = False
        page.click('#refresh')
        page.wait_for_function('document.querySelector("#alert").textContent === ""')
        page = self.open('', routes=self.live_routes())
        page.wait_for_selector('#proposals article')
        self.assertEqual(page.inner_text('#alert').strip(), '')

    def test_filter_announces_result_count(self):
        page = self.open('?fuente=demo')
        page.wait_for_selector('#filters button')
        page.click('#filters button:nth-child(2)')
        self.assertIn('2 propuestas mostradas', page.inner_text('#announce'))
        page.click('#filters button:nth-child(1)')
        self.assertIn('10 propuestas mostradas', page.inner_text('#announce'))

    def test_axe_wcag22_aa_audit(self):
        axe_path = os.environ.get('AXE_CORE_PATH', '')
        if not axe_path or not Path(axe_path).is_file():
            self.skipTest('axe-core no disponible (defina AXE_CORE_PATH=ruta/a/axe.min.js)')
        axe = Path(axe_path).read_text(encoding='utf-8')
        cases = [('lista', '?fuente=demo', 1280, None), ('lista movil', '?fuente=demo', 375, None),
                 ('detalle', '?fuente=demo#propuesta=demo-04', 1280, None), ('detalle movil', '?fuente=demo#propuesta=demo-08', 375, None),
                 ('no encontrado', '?fuente=demo#propuesta=zzz', 1280, None), ('servicio caido', '', 1280, {}),
                 ('en vivo', '', 1280, self.live_routes())]
        for name, query, width, routes in cases:
            page = self.open(query, width=width, routes=routes)
            page.wait_for_timeout(600)
            page.evaluate(axe)
            result = page.evaluate("axe.run(document, {runOnly: {type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}})")
            problems = [f"{v['id']}: {[n['target'] for n in v['nodes']][:3]}" for v in result['violations']]
            self.assertEqual(problems, [], name)


if __name__ == '__main__':
    unittest.main()
