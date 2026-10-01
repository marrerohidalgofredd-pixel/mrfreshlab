import json,tempfile,threading,unittest
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.error import HTTPError
from server_v019 import make_server
class QueueServerTests(unittest.TestCase):
    def test_api_protection_and_no_orders(self):
        with tempfile.TemporaryDirectory() as tmp:
            server=make_server(0,Path(tmp)/'memory.db',input_dir=Path(tmp)/'inputs');thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();base=f'http://127.0.0.1:{server.server_port}'
            try:
                with urlopen(base+'/api/execution') as r:token=json.load(r)['csrf_token']
                req=Request(base+'/api/experiments/action',data=json.dumps({'source':'local','action':'create'}).encode(),headers={'Content-Type':'application/json'})
                with self.assertRaises(HTTPError) as exc:urlopen(req)
                self.assertEqual(exc.exception.code,403);req.add_header('X-MRFRESH-Token',token)
                with urlopen(req) as r:self.assertEqual(json.load(r)['added'],12)
                with urlopen(base+'/api/experiments') as r:state=json.load(r)
                self.assertFalse(state['running']);self.assertEqual(state['total'],12)
                with urlopen(base+'/api/cycle') as r:self.assertEqual(json.load(r)['cursor'],200)
            finally:server.shutdown();server.server_close();thread.join()
