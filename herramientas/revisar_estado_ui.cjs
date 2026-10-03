// Execute the actual delivery's data flow in Node with a minimal DOM stub.
// This is a focused logic regression probe, NOT a browser/accessibility test.
const fs = require('fs');
const vm = require('vm');
const cp = require('child_process');
const path = require('path');
const root = path.resolve(__dirname, '..');
const git = ['-c', `safe.directory=${root.replaceAll('\\', '/')}`, '-C', root];
const revision = cp.execFileSync('git', [...git, 'rev-parse', process.argv[2] || 'origin/claude/interfaz-v040'], {encoding:'utf8'}).trim();
let code = cp.execFileSync('git', [...git, 'show', `${revision}:producto/ui_v040/estado.js`], {encoding:'utf8'});
const tail = 'load();\n})();';
if (!code.trimEnd().endsWith(tail)) throw Error('Startup changed: review probe before reusing');
code = code.trimEnd().slice(0, -tail.length) + `
renderAll = () => {};
once = (id, value, build) => { if (id === 'gate-state') probe.gate = build(); };
probe.api = {load, state, renderGate};
})();`;

async function scenario() {
  const probe = {};
  let routes = {};
  const context = {probe, URL, URLSearchParams, AbortController, setTimeout, clearTimeout,
    setInterval:()=>{}, location:{search:'',href:'http://localhost/estado',hash:''},
    document:{getElementById:()=>({addEventListener:()=>{},classList:{toggle:()=>{}}})},
    window:{addEventListener:()=>{}},
    fetch:async url=>{const [status,data] = routes[url] || [503,{}];
      return {status,ok:status===200,json:async()=>data};}};
  vm.runInNewContext(code, context, {timeout:3000});
  const system = {live_orders_enabled:false};
  routes = {'/api/system':[200,system], '/api/research':[200,{proposals:[]}], '/api/finzon':[200,{}]};
  await probe.api.load();
  routes['/api/system']=[503,{}];
  await probe.api.load();probe.api.renderGate();
  const partial = {system_ok:probe.api.state.system.ok,gate:probe.gate,
    passes:!probe.gate.startsWith('Bloqueado.')};
  // A fresh context is necessary: this branch activates only before any FinZon cache exists.
  const probe2={};context.probe=probe2;
  vm.runInNewContext(code, context, {timeout:3000});
  routes={'/api/system':[200,system],'/api/research':[200,{external_context:{finzon:{status:'FIRST'}}}],'/api/finzon':[404,{}]};
  await probe2.api.load();
  routes['/api/research']=[200,{external_context:{finzon:{status:'SECOND'}}}];
  await probe2.api.load();
  const fallback={expected:'SECOND',actual:probe2.api.state.finzon.lastData.status,
    passes:probe2.api.state.finzon.lastData.status==='SECOND'};
  return {revision,method:'Node VM, source data flow with minimal DOM; not browser QA',
    ui_modified:false,partial_system_failure:partial,finzon_refresh:fallback,
    accepted:partial.passes && fallback.passes};
}
scenario().then(report=>{console.log(JSON.stringify(report,null,2));process.exitCode=report.accepted?0:1;});
