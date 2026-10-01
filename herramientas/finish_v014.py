from pathlib import Path
import json
p=Path('Mrfresh_Trading_Floor_v0.14')
s=(p/'server_v013.py').read_text(encoding='utf-8').replace('v013','v014').replace('0.13','0.14')
needle="                if route == '/health':"
s=s.replace(needle,"""                lab_files={'/laboratorio':('informe.html','text/html'), '/api/lab':('resultados.json','application/json'), '/laboratorio/operaciones.csv':('operaciones.csv','text/csv')}
                if route in lab_files:
                    name,mime=lab_files[route]
                    lab_path=ROOT/'data/laboratorio'/name
                    if not lab_path.exists():
                        return self.send_body(404,'text/plain',b'Ejecuta lab_report.py para generar el laboratorio')
                    return self.send_body(200,mime,lab_path.read_bytes())
"""+needle)
(p/'server_v014.py').write_text(s,encoding='utf-8')
s=(p/'oficina_v013.html').read_text(encoding='utf-8-sig').replace('v013','v014').replace('0.13','0.14')
s=s.replace('<section id="metrics"','<section class="panel"><div class="eyebrow">NUEVO / V0.14</div><h2>Laboratorio histórico BTC</h2><p>Compara cuatro reglas con costes y evaluación separada. Datos recuperados; resultados virtuales separados del Council.</p><a class="legacy" href="/laboratorio">Abrir laboratorio →</a></section><section id="metrics"')
(p/'oficina_v014.html').write_text(s,encoding='utf-8')
(p/'office_v014.js').write_text((p/'office_v013.js').read_text(encoding='utf-8-sig').replace('v013','v014'),encoding='utf-8')
s=(p/'ABRIR_MRFRESH_V013.bat').read_text().replace('server_v013.py','server_v014.py')
s=s.replace('%PY% -X utf8 server_v014.py','%PY% -X utf8 lab_report.py\nif errorlevel 1 goto fallo\n%PY% -X utf8 server_v014.py')
(p/'ABRIR_MRFRESH_V014.bat').write_text(s,encoding='utf-8')
(p/'VERSION.json').write_text(json.dumps(dict(version='0.14',name='Mrfresh Trading Floor — Laboratorio histórico',mode='PAPER_ONLY',released='2026-09-29'),ensure_ascii=False),encoding='utf-8')
