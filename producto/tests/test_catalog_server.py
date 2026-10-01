import json,tempfile,threading,unittest
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.error import HTTPError
from server_v018 import make_server
class CatalogServerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);p=Path(self.tmp.name)
        self.server=make_server(0,p/'memory.db',input_dir=p/'inputs');self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start();self.addCleanup(self.stop)
        self.base=f'http://127.0.0.1:{self.server.server_port}'
    def stop(self):self.server.shutdown();self.server.server_close();self.thread.join()
    def get(self,path):
        with urlopen(self.base+path) as r:return json.load(r)
    def test_catalog_action_protected_and_isolated(self):
        item=self.get('/api/catalog')['items'][0];before=self.get('/api/cycle')
        body={'source':'local','id':item['id'],'revision':0,'action':'evaluate','reason':'Revisión de prueba','request_id':'http-test'}
        req=Request(self.base+'/api/catalog/action',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
        with self.assertRaises(HTTPError) as exc:urlopen(req)
        self.assertEqual(exc.exception.code,403)
        req.add_header('X-MRFRESH-Token',self.get('/api/execution')['csrf_token'])
        with urlopen(req) as r:self.assertEqual(json.load(r)['revision'],1)
        self.assertEqual(self.get('/api/cycle'),before)
    def test_world_read_does_not_advance(self):
        first=self.get('/api/state');second=self.get('/api/state')
        self.assertEqual(first['replay_events'],second['replay_events']);self.assertEqual(first['replay_world']['occupied_desks'],0)
        self.assertEqual(self.get('/api/cycle')['cursor'],200)
