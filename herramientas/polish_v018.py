from pathlib import Path
p=Path('Mrfresh_Trading_Floor_v0.18')
f=p/'catalog.js';s=f.read_text(encoding='utf-8')
s=s.replace("const fmt=n=>", "const metrics={closed_trades:'Operaciones cerradas',return_pct:'Retorno neto (%)',max_drawdown_close_pct:'Caída máxima (%)',risk_blocked:'Bloqueo de riesgo'};\nconst fmt=n=>")
s=s.replace("c.scenario+' · '+c.metric+': '+c.value", "(c.scenario==='base'?'Costes base':'Costes altos')+' · '+metrics[c.metric]+': '+(typeof c.value==='boolean'?(c.value?'Sí':'No'):fmt(c.value))")
s=s.replace("$('source').textContent='Fuente: '","$('provenance').textContent=s.evidence.dataset.symbol+' · '+s.evidence.dataset.timeframe+' · '+s.evidence.dataset.start.slice(0,10)+' → '+s.evidence.dataset.end_exclusive.slice(0,10)+' · datos históricos';$('source').textContent='Fuente: '")
f.write_text(s,encoding='utf-8')
f=p/'estrategias.html';s=f.read_text(encoding='utf-8').replace('<pre id="source"></pre>','<p id="provenance"></p><details><summary>Ver procedencia técnica y parámetros</summary><pre id="source"></pre></details>');f.write_text(s,encoding='utf-8')
