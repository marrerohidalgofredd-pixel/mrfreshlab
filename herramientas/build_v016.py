from pathlib import Path
import json,hashlib
p=Path('Mrfresh_Trading_Floor_v0.16')
s=(p/'server_v015.py').read_text(encoding='utf-8').replace('0.15','0.16')
s=s.replace('from execution import','from office_world import world_state\nfrom execution import')
s=s.replace("'/': ('oficina_v015.html', 'text/html')","'/': ('oficina_v016.html', 'text/html')")
s=s.replace("            files = {","            files = {'/panel':('panel_v016.html','text/html'), '/office_world.js':('office_world.js','text/javascript'), '/office_world.css':('office_world.css','text/css'), '/vendor/three.module.js':('vendor/three.module.js','text/javascript'), '/vendor/three.core.js':('vendor/three.core.js','text/javascript'),")
s=s.replace("                                state['research'] = research_state","""                                state['research'] = research_state
                            lab_ok=False
                            try:
                                lab_data=json.loads((ROOT/'data/laboratorio/resultados.json').read_text(encoding='utf-8'))
                                lab_ok=lab_data.get('mode')=='PAPER_ONLY' and bool(lab_data.get('runs')) and lab_data.get('dataset',{}).get('candles',0)>0
                            except (OSError,ValueError,TypeError):
                                pass
                            state['office_world']=world_state(state,lab_available=lab_ok)""")
(p/'server_v016.py').write_text(s,encoding='utf-8')
s=(p/'oficina_v015.html').read_text(encoding='utf-8').replace('v0.15','v0.16').replace('/ 0.15','/ 0.16').replace('<b>0.15</b>','<b>0.16</b>')
s=s.replace('<main>','<main><p><a class="legacy" href="/">← Volver a la oficina 3D</a></p>')
(p/'panel_v016.html').write_text(s,encoding='utf-8')
(p/'ABRIR_MRFRESH_V016.bat').write_text((p/'ABRIR_MRFRESH_V015.bat').read_text().replace('server_v015','server_v016'),encoding='utf-8')
(p/'VERSION.json').write_text(json.dumps({'version':'0.16','name':'Mrfresh Trading Floor — Living Office 3D','mode':'PAPER_ONLY','released':'2026-09-29'},ensure_ascii=False),encoding='utf-8')
(p/'vendor/PROVENANCE.json').write_text(json.dumps({'library':'three.js','version':'r180 / 0.180.0','source':'https://github.com/mrdoob/three.js/tree/r180','license':'MIT','files':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (p/'vendor').iterdir() if f.is_file()}},indent=2),encoding='utf-8')
print('v0.16 routes, launcher, version and vendor provenance ready')
