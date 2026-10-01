const {chromium}=require('C:/Users/marre/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
 const b=await chromium.launch({channel:'msedge',headless:true});const p=await b.newPage({viewport:{width:1440,height:1000}});const errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto('http://127.0.0.1:8788/');await p.waitForFunction(()=>document.querySelectorAll('#roomCards button').length>=11);
 await p.screenshot({path:'v021-oficina.png',fullPage:true});
 await p.goto('http://127.0.0.1:8788/investigacion');await p.locator('#title').fill('Prueba controlada de investigación');await p.locator('#url').fill('https://example.com/research-fixture');await p.locator('#summary').fill('Prueba de integración de la plantilla de tendencia ya implementada; no es una fuente de estrategia real.');await p.locator('#template').selectOption('trend');await p.locator('#reviewed').check();await p.locator('#submit').click();
 await p.waitForFunction(()=>Array.from(document.querySelectorAll('#proposals .state')).some(x=>/Rechazada|Pendiente del comité/.test(x.textContent)),{},{timeout:120000});
 await p.screenshot({path:'v021-investigacion.png',fullPage:true});
 await p.locator('#title').fill('Prueba de acciones sin datos');await p.locator('#market').selectOption('stocks');await p.locator('#symbol').fill('AAPL');await p.locator('#submit').click();await p.waitForFunction(()=>document.querySelector('#proposals').textContent.includes('Faltan datos del mercado'));
 const state=await (await p.request.get('http://127.0.0.1:8788/api/research')).json();if(state.live_enabled)throw Error('Live gate open');
 const unauthorized=await p.request.post('http://127.0.0.1:8788/api/research/auto',{data:{source:'local',enabled:false}});if(unauthorized.ok())throw Error('Missing auth guard');
 await p.setViewportSize({width:390,height:844});if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw Error('Mobile overflow');await p.screenshot({path:'v021-mobile.png',fullPage:true});
 if(errors.length)throw Error(errors.join('\n'));console.log('Office, automatic pipeline, data gate, token guard, mobile and JS OK');await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
