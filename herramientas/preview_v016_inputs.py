from pathlib import Path
import sys,tempfile
sys.path.insert(0,str(Path('Mrfresh_Trading_Floor_v0.16').resolve()))
from server_v016 import make_server
with tempfile.TemporaryDirectory() as d:
    p=Path(d);inputs=p/'inputs'
    Path('v016-test-input-path.txt').write_text(str(inputs),encoding='utf-8')
    server=make_server(8778,p/'memory.db',input_dir=inputs)
    try:server.serve_forever()
    finally:server.server_close()
