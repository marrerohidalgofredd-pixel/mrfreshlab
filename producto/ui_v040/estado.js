(() => {
'use strict';
const NO = 'No disponible';
const params = new URLSearchParams(location.search);
const DEMO = params.get('fuente') === 'demo';
const API = {system: '/api/system', research: '/api/research', finzon: '/api/finzon'};
const FIX = {system: 'fixtures/system.demo.json', research: 'fixtures/research.demo.json', finzon: 'fixtures/finzon.demo.json'};
const REFRESH_MS = 5000, TIMEOUT_MS = 6000;

// Estados tal como los publica el servicio (research_desk.js). Un estado desconocido se muestra tal cual.
const STATES = {
  INBOX: ['En bandeja', 's-neutral'],
  NEEDS_REVIEW: ['Fuente pendiente de revisión', 's-wait'],
  NEEDS_IMPLEMENTATION: ['Necesita desarrollo', 's-wait'],
  NEEDS_DATA: ['Faltan datos del mercado', 's-wait'],
  PAPER_QUEUED: ['Pruebas PAPER', 's-ok'],
  PAPER_STOPPED: ['Prueba detenida', 's-wait'],
  COMMITTEE_REVIEW: ['Pendiente del comité humano', 's-wait'],
  REJECTED: ['Rechazada por controles', 's-bad'],
  REAL_AREA_BLOCKED: ['Expediente preparado · real bloqueado', 's-ok'],
  ERROR: ['Error: revisar', 's-bad']
};
const TONES = {positive_words: 'Palabras de subida', negative_words: 'Palabras de caída', mixed: 'Palabras mixtas', unclassified: 'Tono no clasificado'};

const $ = id => document.getElementById(id);
const state = {system: blank(), research: blank(), finzon: blank()};
const lastKey = {};
let filter = 'ALL', busy = false, openerId = null, routed = false, wasDetail = false;

function blank() { return {ok: false, data: null, lastData: null, lastOkAt: null, error: null, missing: false, via: null}; }

// --- utilidades de DOM: todo se escribe como texto, nunca como HTML -------------------------------
function h(tag, props, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v == null || v === false) continue;
    if (k === 'class') el.className = v;
    else el.setAttribute(k, v === true ? '' : String(v));
  }
  for (const kid of kids.flat()) {
    if (kid == null || kid === false) continue;
    el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return el;
}
const has = v => v !== undefined && v !== null && v !== '';
const txt = v => !has(v) ? NO : typeof v === 'object' ? clip(JSON.stringify(v), 300) : String(v);
function clip(s, n) { s = String(s); return s.length > n ? s.slice(0, n) + '…' : s; }
function safeUrl(u) {
  if (typeof u !== 'string') return null;
  try { const p = new URL(u, location.href); return (p.protocol === 'http:' || p.protocol === 'https:') ? p.href : null; }
  catch { return null; }
}
function ageText(ms) {
  const s = Math.max(0, Math.round((Date.now() - ms) / 1000));
  if (s < 60) return 'hace ' + s + ' s';
  if (s < 3600) return 'hace ' + Math.round(s / 60) + ' min';
  if (s < 172800) return 'hace ' + Math.round(s / 3600) + ' h';
  return 'hace ' + Math.round(s / 86400) + ' d';
}
function when(iso) {
  const ms = typeof iso === 'string' ? Date.parse(iso) : NaN;
  if (Number.isNaN(ms)) return h('span', null, NO);
  return h('time', {datetime: new Date(ms).toISOString(), title: new Date(ms).toLocaleString('es-ES')}, ageText(ms));
}
function tag(kind) {
  if (DEMO) return h('span', {class: 'tag t-demo'}, 'Demo');
  return kind === 'ctx' ? h('span', {class: 'tag t-ctx'}, 'Contexto externo') : h('span', {class: 'tag t-local'}, 'Servicio local');
}
function cardClass(kind) { return 'card' + (DEMO ? ' demo' : kind === 'ctx' ? ' ctx' : ''); }
function boolText(v, yes, no) { return v === true ? yes : v === false ? no : NO; }
function show(key) { const s = state[key]; return s.ok ? s.data : s.lastData; }

// --- lectura -----------------------------------------------------------------------------------
async function read(key) {
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), TIMEOUT_MS);
  try {
    const r = await fetch(DEMO ? FIX[key] : API[key], {headers: {Accept: 'application/json'}, cache: 'no-store', signal: ctl.signal});
    if (r.status === 404 && key === 'finzon') return {ok: false, missing: true, error: 'No publicado en este servidor'};
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const data = await r.json();
    if (!data || typeof data !== 'object' || Array.isArray(data)) throw new Error('Respuesta inesperada');
    return {ok: true, data};
  } catch (e) {
    return {ok: false, error: e.name === 'AbortError' ? 'Sin respuesta en ' + TIMEOUT_MS / 1000 + ' s' : e.message};
  } finally { clearTimeout(timer); }
}
async function load() {
  if (busy) return;
  busy = true;
  try {
    const keys = ['system', 'research', 'finzon'];
    const results = await Promise.all(keys.map(read));
    keys.forEach((k, i) => {
      const s = state[k], r = results[i];
      s.ok = r.ok; s.error = r.error || null; s.missing = !!r.missing;
      if (r.ok) { s.data = r.data; s.lastData = r.data; s.lastOkAt = Date.now(); if (k === 'finzon') s.via = 'direct'; }
    });
    if (!state.finzon.ok) {   // el contrato admite finzon dentro de /api/research; se recalcula en cada ciclo
      const fresh = state.research.ok ? state.research.data.external_context && state.research.data.external_context.finzon : null;
      if (fresh && typeof fresh === 'object' && !Array.isArray(fresh)) {   // solo cuenta si research respondio en ESTE ciclo
        Object.assign(state.finzon, {ok: true, data: fresh, lastData: fresh, lastOkAt: Date.now(), error: null, missing: false, via: 'research'});
      }
    }
    renderAll();
  } finally { busy = false; }
}

// --- representación ----------------------------------------------------------------------------
function once(id, value, build) {          // solo reconstruye si el contenido cambió: conserva foco y desplegables
  const key = JSON.stringify(value);
  if (lastKey[id] === key) return;
  lastKey[id] = key;
  $(id).replaceChildren(...[].concat(build()).flat().filter(n => n != null && n !== false));
}
function renderAll() {
  renderBanner(); renderOrigins(); renderGate(); renderService(); renderResearch(); renderSources();
  renderRoute(!routed); routed = true;
  for (const id of ['service-section', 'research-section', 'sources-section']) $(id).setAttribute('aria-busy', 'false');
  const ok = ['system', 'research'].filter(k => state[k].ok).length;
  $('updated').textContent = ok === 2 ? 'Última lectura correcta: ' + new Date().toLocaleTimeString('es-ES')
    : ok === 1 ? 'Lectura parcial: una de las dos lecturas principales falló.' : 'Sin lectura correcta del servicio.';
}
function renderBanner() {
  const el = $('banner');
  const never = !state.system.lastOkAt && !state.research.lastOkAt;
  const lost = !DEMO && !state.system.ok && !state.research.ok && !never;
  let msg = null, cls = 'banner';
  if (DEMO) { msg = [h('strong', null, 'Datos de demostración. '), 'Los valores son ejemplos: no son datos actuales, ni del servicio ni del mercado. ', h('a', {href: location.pathname}, 'Ver datos del servicio')]; }
  else if (never && !state.system.ok && !state.research.ok) { cls += ' err'; msg = [h('strong', null, 'No se pudo leer el servicio. '), 'Comprueba que MRFRESHlab esté abierto. Para revisar el diseño sin servicio: ', h('a', {href: '?fuente=demo'}, 'ver con datos de demostración')]; }
  else if (lost) { cls += ' err'; msg = [h('strong', null, 'Sin conexión con el servicio. '), 'Se muestra la última información recibida; no es el estado actual.']; }
  const key = JSON.stringify([cls, msg && msg.map(String)]);
  if (lastKey.banner === key) return;
  lastKey.banner = key;
  if (!msg) { el.hidden = true; el.replaceChildren(); return; }
  el.className = cls; el.hidden = false; el.replaceChildren(...msg);
}
function renderOrigins() {
  const research = show('research'), finzon = show('finzon');
  const rows = [
    ['o-demo', 'Demo', 'Ejemplos para diseñar la pantalla. Nunca son datos actuales.', DEMO],
    ['o-local', 'Servicio local', 'Estado y propuestas que registra MRFRESHlab en este equipo.', !DEMO && (state.system.ok || state.research.ok)],
    ['o-ctx', 'Contexto externo', 'Noticias y Finzon. Informan, no son señales de trading.', !!((research && research.news) || finzon)],
    ['o-none', 'Histórico', 'No incluido en esta pantalla. La repetición histórica está en Ciclo y nunca es PAPER actual.', null],
    ['o-none', 'PAPER actual', 'No incluido en esta pantalla.', null]
  ];
  once('origins', rows.map(r => [r[0], r[3], DEMO]), () => rows.map(([cls, name, desc, on]) =>
    h('li', {class: cls}, h('strong', null, name), h('span', null, on === null ? 'No incluido aquí' : on ? 'Presente en esta pantalla' : 'Sin datos ahora'), h('span', null, desc))));
}
function renderGate() {
  const sys = show('system'), res = show('research');
  const live = sys ? sys.live_orders_enabled : undefined;
  const stale = !state.system.ok && !!state.system.lastData;   // hay una lectura anterior, pero no una confirmación actual
  const gate = res && Array.isArray(res.real_gate) ? res.real_gate : null;
  const sec = $('gate-section');
  sec.classList.toggle('open', live === true);
  sec.classList.toggle('unknown', stale || live === undefined);
  const seen = state.system.lastOkAt ? new Date(state.system.lastOkAt).toLocaleTimeString('es-ES') : '';
  const stateText = stale
    ? 'No se puede confirmar ahora el bloqueo: el servicio no responde. La última lectura (a las ' + seen + ') '
      + (live === false ? 'indicaba órdenes reales desactivadas; no es una confirmación actual.' : live === true ? 'indicaba órdenes reales ACTIVADAS; revísalo de inmediato.' : 'no informaba de este dato.')
    : live === false ? 'Bloqueado. El servicio informa que las órdenes reales están desactivadas.'
    : live === true ? 'Atención: el servicio informa órdenes reales activadas. Revísalo de inmediato.'
    : 'No se puede confirmar el bloqueo: el servicio no ha informado de este dato.';
  once('gate-state', [stateText], () => stateText);
  if (live === true && !lastKey.alerted) { lastKey.alerted = true; $('alert').textContent = stateText; }
  else if (live !== true && lastKey.alerted) { lastKey.alerted = false; $('alert').textContent = ''; }
  once('gate-list', [gate], () => gate && gate.length ? gate.map(g => h('li', null, txt(g))) : h('li', null, 'Condiciones para operar en real: ' + NO));
}
function tile(name, value, opts = {}) {
  return h('div', {class: 'tile' + (opts.bad ? ' bad' : '')}, h('dt', null, name), h('dd', null, value, opts.sub ? h('span', {class: 'sub'}, opts.sub) : null));
}
function connectionRows() {
  return [['system', '/api/system'], ['research', '/api/research'], ['finzon', '/api/finzon']].map(([k, path]) => {
    const s = state[k];
    let status = s.ok ? (s.via === 'research' ? 'Correcta (publicada dentro de /api/research)' : 'Correcta') : s.missing ? 'No publicado en este servidor' : 'Error: ' + txt(s.error);
    if (!s.ok && s.lastOkAt && !s.missing) status += ' · se muestra el dato anterior';
    if (!s.ok && s.missing && s.lastData) status += ' · se muestra la última copia recibida dentro de /api/research';
    return h('tr', null, h('td', null, DEMO ? 'Ejemplo ' + path.replace('/api/', '') : path), h('td', null, status), h('td', null, s.lastOkAt ? when(new Date(s.lastOkAt).toISOString()) : NO));
  });
}
function renderService() {
  const sys = show('system'), res = show('research');
  once('service', [sys, res && res.auto_paper, DEMO, ['system', 'research', 'finzon'].map(k => [state[k].ok, state[k].error, state[k].missing, state[k].via, state[k].lastOkAt && Math.floor(state[k].lastOkAt / 5000)])], () => {
    const out = [];
    if (!sys) out.push(h('p', {class: 'notice'}, 'Identidad del servicio: ' + NO + (state.system.error ? ' (' + state.system.error + ')' : '')));
    else out.push(!state.system.ok ? h('p', {class: 'notice warn'}, 'El servicio no responde ahora. Lo que sigue es la última lectura (a las ' + new Date(state.system.lastOkAt).toLocaleTimeString('es-ES') + '), no el estado actual.') : null,
      h('dl', {class: 'tiles'},
      tile('Versión', txt(sys.version), {sub: DEMO ? 'Demo' : 'Servicio local'}),
      tile('Modo', txt(sys.mode)),
      tile('Órdenes reales', sys.live_orders_enabled === false ? 'Desactivadas' : sys.live_orders_enabled === true ? 'ACTIVADAS' : NO, {bad: sys.live_orders_enabled === true}),
      tile('Procesos de fondo', boolText(sys.workers_enabled, 'Activos', 'Detenidos')),
      tile('Red de investigación', boolText(sys.research_network_enabled, 'Habilitada', 'Deshabilitada')),
      tile('Pruebas PAPER automáticas', res ? boolText(res.auto_paper, 'Activadas', 'En pausa') : NO),
      tile('Puerto', txt(sys.port)),
      tile('Carpeta de datos', txt(sys.data_root))));
    out.push(h('h3', null, 'Lecturas'));
    out.push(h('div', {class: 'scroll'}, h('table', null, h('caption', {class: 'sr'}, 'Estado de cada lectura del servicio'), h('thead', null, h('tr', null, h('th', {scope: 'col'}, 'Origen'), h('th', {scope: 'col'}, 'Estado'), h('th', {scope: 'col'}, 'Último dato correcto'))), h('tbody', null, connectionRows()))));
    return out;
  });
}
function proposalCard(p) {  // vive bajo el h2 «Investigación»: su titular es un h3
  const [label, cls] = STATES[p.state] || [txt(p.state), 's-neutral'];
  const url = safeUrl(p.url);
  const votes = p.committee && Array.isArray(p.committee.votes) ? p.committee.votes : [];
  return h('article', {class: cardClass('local')},
    h('h3', null, txt(p.title)),
    h('p', {class: 'state ' + cls}, label),
    h('p', null, has(p.reason) ? txt(p.reason) : 'Motivo: ' + NO),
    h('p', {class: 'meta'}, tag('local'), txt(p.market), ' · ', txt(p.symbol)),
    h('p', {class: 'meta'}, 'Registrada: ', when(p.created_at)),
    h('p', {class: 'meta'}, 'Fuente revisada por una persona: ', boolText(p.reviewed, 'sí', 'no')),
    votes.length ? h('ul', {class: 'votes', 'aria-label': 'Votos del comité por reglas'}, votes.map(v => h('li', null, (v.pass === true ? 'Aprobó' : v.pass === false ? 'Rechazó' : 'Sin voto') + ' · ' + txt(v.role) + ': ' + txt(v.reason)))) : null,
    h('p', {class: 'meta'}, url ? h('a', {href: url, target: '_blank', rel: 'noreferrer noopener'}, 'Consultar la fuente (se abre en otra pestaña)') : 'Fuente: enlace no válido o no disponible'),
    has(p.catalog_id) ? h('p', {class: 'meta'}, h('a', {href: '/estrategias'}, 'Ver evidencia en el catálogo')) : null,
    has(p.job_id) ? h('p', {class: 'meta'}, 'Prueba: ' + txt(p.job_id)) : null,
    has(p.id) ? h('p', {class: 'meta'}, detailLink(p)) : h('p', {class: 'meta'}, 'Detalle no disponible: la propuesta no trae identificador.'));
}
function detailLink(p) {
  const id = String(p.id);
  const a = h('a', {href: '#propuesta=' + encodeURIComponent(id), class: 'detail-link', 'data-pid': id}, 'Ver detalle de «' + clip(txt(p.title), 60) + '»');
  a.addEventListener('click', () => { openerId = id; });
  return a;
}
function renderResearch() {
  const res = show('research');
  const list = res && Array.isArray(res.proposals) ? res.proposals : null;
  once('research-meta', [list && list.length, res && res.auto_paper, state.research.ok, state.research.error], () => {
    if (!res) return h('p', {class: 'notice'}, 'Propuestas: ' + NO + (state.research.error ? ' (' + state.research.error + ')' : ''));
    if (!list) return h('p', {class: 'notice'}, 'Propuestas: ' + NO);
    return [h('p', null, list.length + (list.length === 1 ? ' propuesta registrada.' : ' propuestas registradas.') + ' Los estados son los que informa el servicio: «En bandeja» no significa aprobada.'),
      !state.research.ok ? h('p', {class: 'notice warn'}, 'Mostrando la última lectura correcta. Error actual: ' + txt(state.research.error)) : null];
  });
  const counts = {};
  for (const p of list || []) counts[p.state] = (counts[p.state] || 0) + 1;
  const order = [...Object.keys(STATES).filter(s => counts[s]), ...Object.keys(counts).filter(s => !STATES[s])];
  if (filter !== 'ALL' && !counts[filter]) filter = 'ALL';
  once('filters', [counts, filter], () => !list ? [] : [chip('ALL', 'Todas (' + list.length + ')'), ...order.map(s => chip(s, (STATES[s] ? STATES[s][0] : txt(s)) + ' (' + counts[s] + ')'))]);
  const shown = (list || []).filter(p => filter === 'ALL' || p.state === filter);
  once('proposals', [shown, DEMO], () => shown.length ? shown.map(proposalCard) : (list ? h('p', {class: 'notice'}, 'No hay propuestas en este estado.') : []));
}
function chip(value, label) {
  const b = h('button', {type: 'button', 'aria-pressed': String(filter === value)}, label);
  b.addEventListener('click', () => { filter = value; lastKey.filters = lastKey.proposals = null; renderResearch(); const n = document.querySelectorAll('#proposals article').length; $('announce').textContent = n + (n === 1 ? ' propuesta mostrada.' : ' propuestas mostradas.'); const again = [...document.querySelectorAll('#filters button')].find(x => x.textContent === label); if (again) again.focus(); });
  return b;
}
function renderSources() {
  const res = show('research'), news = res && res.news;
  once('news', [news, state.research.ok, DEMO], () => {
    if (!news || typeof news !== 'object') return h('p', {class: 'notice'}, 'Noticias: ' + NO);
    const sources = news.sources && typeof news.sources === 'object' ? Object.entries(news.sources) : [];
    const heads = Array.isArray(news.headlines) ? news.headlines.slice(0, 12) : [];
    return [
      has(news.note) ? h('p', {class: 'muted'}, txt(news.note)) : null,
      sources.length ? h('div', {class: 'scroll'}, h('table', null, h('caption', {class: 'sr'}, 'Estado de consulta de cada fuente de noticias'), h('thead', null, h('tr', null, h('th', {scope: 'col'}, 'Fuente'), h('th', {scope: 'col'}, 'Consulta'), h('th', {scope: 'col'}, 'Última consulta'))),
        h('tbody', null, sources.map(([name, v]) => h('tr', null, h('td', null, name), h('td', null, v && v.ok === true ? 'Correcta' : v && v.ok === false ? 'Con error' : NO), h('td', null, when(v && v.at))))))) : null,
      h('div', {class: 'list', style: null}, heads.map(n => {
        const url = safeUrl(n.url);
        return h('article', {class: cardClass('ctx')},
          h('h4', null, url ? h('a', {href: url, target: '_blank', rel: 'noreferrer noopener'}, txt(n.title)) : txt(n.title)),
          h('p', {class: 'meta'}, tag('ctx'), txt(n.source)),
          h('p', {class: 'meta'}, 'Publicada: ', has(n.published) ? when(n.published) : 'Fecha desconocida', ' · ', n.fresh === true ? 'Últimas 72 horas' : 'Antigua o sin fecha'),
          h('p', {class: 'meta'}, (TONES[n.tone] || 'Tono no clasificado') + ' · no es una señal de trading'));
      }))
    ];
  });
  renderFinzon();
}
function renderFinzon() {
  const f = show('finzon'), s = state.finzon;
  once('finzon', [f, s.ok, s.error, s.missing, s.via, DEMO, s.lastOkAt && Math.floor(s.lastOkAt / 5000)], () => {
    if (!f) return h('p', {class: 'notice'}, s.missing ? 'Este servidor aún no publica /api/finzon (extensión de la rama de Codex). Esta sección se llenará cuando esté disponible.' : 'Contexto de Finzon: ' + NO + (s.error ? ' (' + s.error + ')' : ''));
    const errors = Array.isArray(f.errors) ? f.errors : [];
    const records = f.records && typeof f.records === 'object' ? Object.entries(f.records) : [];
    return [
      h('dl', {class: 'tiles'},
        tile('Estado', txt(f.status)),
        tile('En ejecución', boolText(f.running, 'Sí', 'No')),
        tile('Modo', f.mode === 'EXTERNAL_CONTEXT_ONLY' ? 'Solo contexto externo' : txt(f.mode)),
        tile('Órdenes reales', f.live_orders_enabled === false ? 'Desactivadas' : f.live_orders_enabled === true ? 'ACTIVADAS' : NO, {bad: f.live_orders_enabled === true})),
      f.status === 'PLAN_REQUIRED' ? h('p', {class: 'notice warn'}, 'El proveedor pide un plan. Esto no significa que debas depositar ni pagar; el bloqueo real sigue igual.') : null,
      !s.ok && s.lastData ? h('p', {class: 'notice warn'}, s.via === 'research' ? 'No hay una lectura actual de Finzon. Se muestra la última copia recibida dentro de /api/research.' : 'Mostrando la última lectura correcta. Error actual: ' + txt(s.error)) : null,
      errors.length ? h('ul', {class: 'votes', 'aria-label': 'Errores del proveedor'}, errors.map(e => h('li', null, 'Error: ' + txt(e)))) : null,
      records.length ? h('div', {class: 'list'}, records.map(([key, o]) => {
        o = o && typeof o === 'object' ? o : {};
        return h('article', {class: cardClass('ctx')},
          h('h4', null, key),
          h('p', {class: 'meta'}, tag('ctx'), txt(o.provider), ' · ', txt(o.tool)),
          h('p', {class: 'meta'}, 'Argumentos: ' + txt(o.arguments)),
          h('p', {class: 'meta'}, 'Recibido: ', when(o.received_at)),
          h('p', {class: 'meta'}, 'Hora de la fuente: ', has(o.source_time) ? when(o.source_time) : NO),
          h('p', {class: 'meta'}, 'Estado de la caché: ' + txt(o.cache_state)),
          has(o.source_hash) ? h('p', {class: 'meta', title: String(o.source_hash)}, 'Huella: ' + clip(o.source_hash, 12)) : null,
          has(o.payload) ? h('details', null, h('summary', null, 'Ver contenido recibido (texto, no se ejecuta)'), h('pre', null, clip(typeof o.payload === 'string' ? o.payload : JSON.stringify(o.payload, null, 2), 4000))) : h('p', {class: 'meta'}, 'Contenido: ' + NO));
      })) : h('p', {class: 'notice'}, 'Observaciones recibidas: ' + NO)
    ];
  });
}

// --- detalle de propuesta (solo con los campos que publica /api/research) ---------------------------
const MEANING = {
  INBOX: ['Está registrada y todavía no se ha revisado.', 'No está aprobada ni probada.'],
  NEEDS_REVIEW: ['Una persona debe comprobar que la fuente dice lo que afirma el título.', 'El contenido de la fuente no está verificado.'],
  NEEDS_IMPLEMENTATION: ['Las reglas todavía no se pueden probar porque falta desarrollarlas.', 'No hay resultados de pruebas.'],
  NEEDS_DATA: ['Faltan datos validados del mercado o del símbolo para poder probarla.', 'No se ha probado con datos.'],
  PAPER_QUEUED: ['Está en cola o en prueba en modo PAPER.', 'No significa que sea rentable ni que opere con dinero.'],
  PAPER_STOPPED: ['La prueba se detuvo antes de terminar.', 'No hay conclusión sobre la propuesta.'],
  COMMITTEE_REVIEW: ['Superó las pruebas automáticas y espera la revisión de una persona.', 'No demuestra que vaya a funcionar en el futuro.'],
  REJECTED: ['Los controles automáticos la descartaron.', 'No avanza en el recorrido.'],
  REAL_AREA_BLOCKED: ['Hay un expediente preparado para revisión.', 'El área de dinero real sigue bloqueada: no se puede operar.'],
  ERROR: ['Falló al procesarse.', 'No hay un resultado fiable: hay que revisarla.']
};
const FLOW = ['INBOX', 'NEEDS_REVIEW', 'NEEDS_IMPLEMENTATION', 'NEEDS_DATA', 'PAPER_QUEUED', 'COMMITTEE_REVIEW', 'REAL_AREA_BLOCKED'];
const KNOWN = new Set(['id', 'title', 'state', 'reason', 'url', 'market', 'symbol', 'created_at', 'reviewed', 'job_id', 'catalog_id', 'committee']);

function routeId() {
  const m = /^#propuesta=(.*)$/.exec(location.hash);
  if (!m) return null;
  try { return decodeURIComponent(m[1]); } catch { return ''; }
}
function whenFull(iso) {
  const ms = typeof iso === 'string' ? Date.parse(iso) : NaN;
  if (Number.isNaN(ms)) return h('span', null, NO);
  return h('time', {datetime: new Date(ms).toISOString()}, new Date(ms).toLocaleString('es-ES') + ' (' + ageText(ms) + ')');
}
function row(name, value) { return h('tr', null, h('th', {scope: 'row'}, name), h('td', null, value)); }
function detailNodes(p, matches, res) {
  const [label, cls] = STATES[p.state] || [txt(p.state), 's-neutral'];
  const meaning = MEANING[p.state];
  const url = safeUrl(p.url);
  const votes = p.committee && Array.isArray(p.committee.votes) ? p.committee.votes : [];
  const yes = votes.filter(v => v && v.pass === true).length, no = votes.filter(v => v && v.pass === false).length;
  const extra = Object.entries(p).filter(([k]) => !KNOWN.has(k));
  const gate = res && Array.isArray(res.real_gate) ? res.real_gate : null;
  const inFlow = FLOW.includes(p.state);
  return [
    h('a', {href: '#research-section', class: 'back'}, '← Volver a la lista de propuestas'),
    h('h2', {id: 'detail-title', tabindex: '-1'}, txt(p.title)),
    h('p', {class: 'd-state ' + cls}, tag('local'), label),
    h('p', {class: 'd-warn'}, 'Esta ficha dice en qué punto está la propuesta. No indica rentabilidad, no es una recomendación y no autoriza a operar.'),
    !state.research.ok ? h('p', {class: 'notice warn'}, 'El servicio no responde ahora: esta ficha es de la última lectura correcta.') : null,
    matches > 1 ? h('p', {class: 'notice warn'}, 'Atención: el servicio envió ' + matches + ' propuestas con este mismo identificador. Se muestra la primera.') : null,
    h('section', {class: 'd-block', 'aria-labelledby': 'd-mean'}, h('h3', {id: 'd-mean'}, 'Qué significa este estado'),
      meaning ? h('div', {class: 'mean'}, h('div', null, h('strong', null, 'Significa'), meaning[0]), h('div', null, h('strong', null, 'No significa'), meaning[1]))
        : h('p', {class: 'notice'}, 'Estado no reconocido por esta pantalla: se muestra tal como lo informa el servicio (' + txt(p.state) + ').')),
    h('section', {class: 'd-block', 'aria-labelledby': 'd-flow'}, h('h3', {id: 'd-flow'}, 'Recorrido orientativo'),
      h('ol', {class: 'flow'}, FLOW.map(k => h('li', {'aria-current': k === p.state ? 'step' : null}, STATES[k][0] + (k === p.state ? ' (actual)' : '')))),
      h('p', {class: 'muted'}, inFlow ? 'Es una guía: no toda propuesta pasa por todos los pasos y el orden real lo decide el servicio.'
        : 'Fuera del recorrido: este estado no corresponde a un paso normal del avance (' + label + ').')),
    h('section', {class: 'd-block', 'aria-labelledby': 'd-data'}, h('h3', {id: 'd-data'}, 'Datos registrados'),
      h('div', {class: 'scroll'}, h('table', {class: 'd-table'}, h('caption', {class: 'sr'}, 'Datos registrados de la propuesta'), h('tbody', null,
        row('Identificador', txt(p.id)),
        row('Mercado', txt(p.market)),
        row('Símbolo', txt(p.symbol)),
        row('Registrada', whenFull(p.created_at)),
        row('Fuente revisada por una persona', boolText(p.reviewed, 'Sí', 'No')),
        row('Motivo informado', has(p.reason) ? txt(p.reason) : NO),
        row('Prueba (job)', txt(p.job_id)),
        row('Evidencia', has(p.catalog_id) ? h('span', null, 'Registro ' + txt(p.catalog_id) + ' · ', h('a', {href: '/estrategias'}, 'abrir el catálogo')) : NO),
        row('Fuente', url ? h('a', {href: url, target: '_blank', rel: 'noreferrer noopener'}, 'Consultar la fuente (se abre en otra pestaña)') : 'Enlace no válido o no disponible'))))),
    h('section', {class: 'd-block', 'aria-labelledby': 'd-com'}, h('h3', {id: 'd-com'}, 'Comité por reglas'),
      votes.length ? [h('p', null, yes + ' a favor, ' + no + ' en contra' + (votes.length - yes - no ? ', ' + (votes.length - yes - no) + ' sin voto claro' : '') + '.'),
        h('ul', {class: 'votes', 'aria-label': 'Votos del comité por reglas'}, votes.map(v => h('li', null, (v && v.pass === true ? 'A favor' : v && v.pass === false ? 'En contra' : 'Sin voto claro') + ' · ' + txt(v && v.role) + ': ' + txt(v && v.reason))))]
        : h('p', {class: 'notice'}, 'Sin votos registrados.'),
      h('p', {class: 'muted'}, 'Un comité por reglas no es una aprobación para operar.')),
    h('section', {class: 'd-block', 'aria-labelledby': 'd-real'}, h('h3', {id: 'd-real'}, 'Para operar con dinero real'),
      gate && gate.length ? h('ul', null, gate.map(g => h('li', null, txt(g)))) : h('p', {class: 'notice'}, 'Condiciones para operar en real: ' + NO)),
    extra.length ? h('section', {class: 'd-block', 'aria-labelledby': 'd-extra'}, h('h3', {id: 'd-extra'}, 'Otros campos enviados por el servicio'),
      h('p', {class: 'muted'}, 'Esta pantalla no los interpreta; se muestran como texto.'),
      h('details', null, h('summary', null, 'Ver ' + extra.length + (extra.length === 1 ? ' campo' : ' campos')), h('pre', null, clip(JSON.stringify(Object.fromEntries(extra), null, 2), 4000)))) : null
  ];
}
function renderDetail(id) {
  const res = show('research'), list = res && Array.isArray(res.proposals) ? res.proposals : null;
  const matches = list ? list.filter(x => x && has(x.id) && String(x.id) === id) : [];
  const key = [id, matches[0] || null, matches.length, res && res.real_gate, state.research.ok, state.research.error, !!res];
  once('detail-view', key, () => {
    const back = h('a', {href: '#research-section', class: 'back'}, '← Volver a la lista de propuestas');
    if (!res) return [back, h('h2', {id: 'detail-title', tabindex: '-1'}, 'Detalle de propuesta'), h('p', {class: 'notice'}, state.research.error ? 'No se pudo leer la propuesta: ' + state.research.error : 'Leyendo el servicio…')];
    if (!matches.length) return [back, h('h2', {id: 'detail-title', tabindex: '-1'}, 'Propuesta no encontrada'),
      h('p', {class: 'notice'}, list ? 'El servicio no tiene ahora ninguna propuesta con ese identificador. Puede haberse eliminado o el enlace ser incorrecto.' : 'Propuestas: ' + NO)];
    return detailNodes(matches[0], matches.length, res);
  });
}
function renderRoute(moveFocus) {
  const id = routeId(), isDetail = id !== null;
  $('list-view').hidden = isDetail;
  $('detail-view').hidden = !isDetail;
  document.title = isDetail ? 'Detalle de propuesta · MRFRESHlab' : 'MRFRESHlab · Estado e investigación';
  if (isDetail) renderDetail(id);
  if (!moveFocus) { wasDetail = isDetail; return; }
  if (isDetail) {
    const title = $('detail-title');
    if (title) title.focus();
    $('announce').textContent = 'Detalle de propuesta abierto: ' + (title ? title.textContent : '');
    window.scrollTo(0, 0);
  } else if (wasDetail) {
    const opener = openerId && [...document.querySelectorAll('a.detail-link')].find(a => a.getAttribute('data-pid') === openerId);
    const target = opener || $('h-inv');
    if (target === $('h-inv')) target.setAttribute('tabindex', '-1');
    target.focus();
    $('announce').textContent = 'Lista de propuestas';
  }
  wasDetail = isDetail;
}
window.addEventListener('hashchange', () => renderRoute(true));

$('refresh').addEventListener('click', () => { load(); });
setInterval(() => { if (!document.hidden) load(); }, REFRESH_MS);
load();
})();
