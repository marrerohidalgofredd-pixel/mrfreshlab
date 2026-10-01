from pathlib import Path
p=Path('Mrfresh_Trading_Floor_v0.16')
f=p/'oficina_v016.html';s=f.read_text(encoding='utf-8');s=s.replace('<title>','<link rel="icon" href="data:,"><title>')
s=s.replace('<button id="motion"','<button id="labelsToggle" aria-pressed="true">Rótulos visibles</button><button id="motion"')
f.write_text(s,encoding='utf-8')
f=p/'office_world.js';s=f.read_text(encoding='utf-8').replace('angle=.72,zoom=1,','angle=.72,zoom=1.15,').replace('angle=.72;zoom=1;','angle=.72;zoom=1.15;').replace('extent=aspect<1.1?24/aspect:22','extent=aspect<1.5?24/aspect:17').replace('key===id?.15:0','key===id ? .15 : 0')
s=s.replace("$('preview').onclick=", "$('labelsToggle').onclick=()=>{labels.hidden=!labels.hidden;$('labelsToggle').textContent=labels.hidden?'Mostrar rótulos':'Rótulos visibles';$('labelsToggle').setAttribute('aria-pressed',!labels.hidden)};\n$('preview').onclick=")
f.write_text(s,encoding='utf-8')
f=p/'office_world.css';s=f.read_text(encoding='utf-8').replace("@import url('data:text/css,');\n",'').replace('#motion{','#labelsToggle,#motion{');f.write_text(s,encoding='utf-8')
