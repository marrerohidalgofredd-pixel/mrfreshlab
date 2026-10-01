import json, tempfile, threading, unittest
from pathlib import Path
from urllib.request import urlopen
from server_v014 import make_server

class LabServerTests(unittest.TestCase):
    def test_lab_routes_and_no_council_pollution(self):
        with tempfile.TemporaryDirectory() as d:
            server=make_server(0,Path(d)/'memory.db',input_dir=Path(d)/'inputs')
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                base=f'http://127.0.0.1:{server.server_port}'
                for route in ['/','/laboratorio','/laboratorio/operaciones.csv','/office_v014.js']:
                    with urlopen(base+route) as r:self.assertEqual(r.status,200)
                with urlopen(base+'/api/lab') as r:lab=json.load(r)
                self.assertEqual(len(lab['runs']),16)
                with urlopen(base+'/api/state') as r:state=json.load(r)
                self.assertEqual(state['council']['quorum'],0)
                self.assertEqual(state['trade_intent']['action'],'NO_TRADE')
                self.assertFalse(state['risk_gate']['live_orders_enabled'])
            finally:server.shutdown();server.server_close();thread.join()
