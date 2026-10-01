import sys,tempfile
from pathlib import Path
version=sys.argv[1]
sys.path.insert(0,str(Path(f'Mrfresh_Trading_Floor_v0.{version}').resolve()))
module=__import__(f'server_v0{version}')
with tempfile.TemporaryDirectory() as d:
    server=module.make_server(int(sys.argv[2]),Path(d)/'memory.db',input_dir=Path(d)/'inputs')
    try:server.serve_forever()
    finally:server.server_close()
