from pathlib import Path
p=Path('Mrfresh_Trading_Floor_v0.18')
s=(p/'server_v017.py').read_text(encoding='utf-8').replace('0.17','0.18')
s=s.replace('import secrets','import secrets\nimport hashlib\nfrom strategy_catalog import Catalog\nfrom office_replay import replay_world')
s=s.replace('token=secrets.token_urlsafe(32)',"catalog=Catalog(path.parent/'strategy_catalog.db')\n    lab_path=ROOT/'data/laboratorio/resultados.json'\n    if lab_path.exists():catalog.import_lab(json.loads(lab_path.read_text(encoding='utf-8')),hashlib.sha256((ROOT/'research_lab.py').read_bytes()).hexdigest())\n    token=secrets.token_urlsafe(32)")
s=s.replace("if route=='/api/cycle/advance':", "if route=='/api/catalog/action':\n                        if body['source']!='local':raise ValueError('Catálogo local requerido')\n                        result=catalog.act(body['id'],body['action'],body['revision'],body['reason'],body['request_id'])\n                    elif route=='/api/cycle/advance':")
s=s.replace("files = {", "files = {'/estrategias':('estrategias.html','text/html'),'/catalog.js':('catalog.js','text/javascript'),")
s=s.replace("('office_world.js','text/javascript')", "('office_world_v018.js','text/javascript')").replace("('oficina_v017.html'", "('oficina_v018.html'")
s=s.replace("if route=='/api/cycle':", "if route=='/api/catalog':\n                    with lock:result=catalog.snapshot()\n                    return self.send_body(200,'application/json',json.dumps(result,ensure_ascii=False,allow_nan=False).encode())\n                if route=='/api/cycle':")
s=s.replace("state['office_world']=world_state(state,lab_available=lab_ok)","state['office_world']=world_state(state,lab_available=lab_ok)\n                            snap=cycle.snapshot()\n                            state['replay_world']=replay_world(state['office_world'],snap,catalog.snapshot())\n                            state['replay_events']=snap['events']\n                            state['replay_time']=snap['market_time']")
(p/'server_v018.py').write_text(s,encoding='utf-8')
h=(p/'oficina_v017.html').read_text(encoding='utf-8').replace('0.17','0.18')
h=h.replace('<a class="link" href="/ciclo">','<a class="link" href="/estrategias">Estrategias ↗</a><a class="link" href="/ciclo">')
h=h.replace('<button id="preview"','<button id="replay" aria-pressed="false">Histórico PAPER</button><button id="preview"')
h=h.replace('<section class="room-section">','<section class="panel" style="margin-top:20px"><h2>Eventos del histórico PAPER</h2><p id="replayTime">Sin lectura</p><div id="replayEvents"></div><a href="/ciclo">Avanzar el histórico →</a></section><section class="room-section">')
h=h.replace('</head>','<style>header{height:auto;min-height:90px;flex-wrap:wrap;padding-top:12px;padding-bottom:12px}#replayEvents{display:flex;gap:8px;flex-wrap:wrap}#replayEvents button{background:#244c46;border:1px solid #42796b;border-radius:6px;padding:9px;font-size:11px}.scene-toolbar{flex-wrap:wrap}</style></head>')
(p/'oficina_v018.html').write_text(h,encoding='utf-8')
j=(p/'office_world.js').read_text(encoding='utf-8')
j=j.replace('let scene,camera',"let historical=false,lastState=null;\nlet scene,camera")
j=j.replace("'DATOS LOCALES'","(historical?'HISTÓRICO PAPER':'DATOS LOCALES')")
j=j.replace('const key=active+mode','const key=active+mode+historical')
j=j.replace('[preview,world.rooms','[preview,historical,world.rooms')
j=j.replace("function setPreview(value){", "function setPreview(value){historical=false;if(lastState)world=lastState.office_world;$('replay').setAttribute('aria-pressed',false);$('modeBanner').textContent='PREVISUALIZACIÓN DE DISEÑO · no activa funciones';")
j=j.replace("const state=await response.json(),next=state.office_world;", "const state=await response.json();lastState=state;renderReplay(state);const next=historical?state.replay_world:state.office_world;")
j=j.replace("'Estado local conectado'","(historical?'Histórico PAPER conectado':'Estado local conectado')")
j=j.replace("$('detailStatus').textContent=ready?'EQUIPADO EN EL ESTADO REAL':'ESPACIO RESERVADO';", "$('detailStatus').textContent=ready?(historical?'EQUIPADO · HISTÓRICO PAPER':'EQUIPADO EN EL ESTADO REAL'):'ESPACIO RESERVADO';")
j=j.replace("$('labelsToggle').onclick", """const eventRooms={DATA_VALIDATED:'laboratorio',ANALYSIS_READY:'laboratorio',COUNCIL_DECIDED:'consejo',RISK_CHECKED:'riesgo',TRADE_INTENT:'ejecucion',PAPER_OPENED:'ejecucion',PAPER_CLOSED:'ejecucion',EXPERIENCE_SAVED:'experiencia',KILL_SWITCH:'riesgo',NO_TRADE:'consejo'};
const eventNames={DATA_VALIDATED:'Datos comprobados',ANALYSIS_READY:'Análisis listo',COUNCIL_DECIDED:'Decisión',RISK_CHECKED:'Riesgo',PAPER_OPENED:'Entrada PAPER',PAPER_CLOSED:'Cierre PAPER',EXPERIENCE_SAVED:'Resultado guardado',NO_TRADE:'Sin entrada',TRADE_INTENT:'Intención',KILL_SWITCH:'Bloqueo'};
function chooseReplay(){if(!lastState)return;historical=true;preview=false;world=lastState.replay_world;$('replay').setAttribute('aria-pressed',true);$('actual').setAttribute('aria-pressed',false);$('preview').setAttribute('aria-pressed',false);$('modeBanner').hidden=false;$('modeBanner').textContent='HISTÓRICO PAPER · salas vinculadas al replay, sin datos actuales ni órdenes reales';applyWorld(true)}
$('replay').onclick=chooseReplay;
function renderReplay(state){$('replayTime').textContent='Última vela procesada: '+state.replay_time+' · los botones muestran registros guardados';$('replayEvents').replaceChildren(...state.replay_events.slice(0,10).map(e=>{const b=document.createElement('button');b.textContent='#'+e.seq+' · '+(eventNames[e.kind]||e.kind);b.onclick=()=>{chooseReplay();select(eventRooms[e.kind]||'laboratorio');$('eventBubble').textContent='Registro #'+e.seq+' · vela '+e.bar+' · '+(eventNames[e.kind]||e.kind);$('eventBubble').hidden=false;setTimeout(()=>$('eventBubble').hidden=true,5000)};return b}));}
$('labelsToggle').onclick""")
(p/'office_world_v018.js').write_text(j,encoding='utf-8')
(p/'ABRIR_MRFRESH_V018.bat').write_text((p/'ABRIR_MRFRESH_V017.bat').read_text().replace('server_v017.py --open','server_v018.py --port 8781 --open'),encoding='utf-8')
