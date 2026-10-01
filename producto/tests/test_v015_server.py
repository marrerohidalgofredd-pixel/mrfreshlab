import json,tempfile,threading,unittest
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.error import HTTPError
from server_v015 import make_server

class ExecutionServerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();p=Path(self.tmp.name)
        self.server=make_server(0,p/'memory.db',input_dir=p/'inputs');self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.base=f'http://127.0.0.1:{self.server.server_port}'
        self.token=self.get('/api/execution')['csrf_token']
    def tearDown(self):self.server.shutdown();self.server.server_close();self.thread.join();self.tmp.cleanup()
    def get(self,path):
        with urlopen(self.base+path) as r:return json.load(r)
    def post(self,path,body,token=True,origin=None):
        headers={'Content-Type':'application/json'}
        if token:headers['X-MRFRESH-Token']=self.token
        if origin:headers['Origin']=origin
        with urlopen(Request(self.base+path,data=json.dumps(body).encode(),headers=headers)) as r:return json.load(r)
    def test_demo_isolated_and_lab_preserved(self):
        before=self.get('/api/state')
        result=self.post('/api/execution/demo',{'source':'demo','request_id':'demo'})
        self.assertEqual(result['close']['status'],'PAPER_CLOSED')
        after=self.get('/api/state');self.assertEqual(before['council'],after['council']);self.assertEqual(after['execution']['accounts'],{})
        self.assertEqual(len(self.get('/api/lab')['runs']),16)
    def test_mutations_require_token_and_origin(self):
        for token,origin in [(False,None),(True,'https://evil.example')]:
            with self.assertRaises(HTTPError) as cm:self.post('/api/execution/kill',{'source':'demo','enabled':True,'request_id':'x'},token,origin)
            self.assertEqual(cm.exception.code,403)
    def test_no_demo_from_local_or_unknown_source(self):
        for source in ['local','bad']:
            with self.assertRaises(HTTPError) as cm:self.post('/api/execution/demo',{'source':source,'request_id':'x'})
            self.assertEqual(cm.exception.code,400)
    def test_kill_then_unblock_demo(self):
        self.post('/api/execution/kill',{'source':'demo','enabled':True,'request_id':'k'})
        self.assertEqual(self.post('/api/execution/demo',{'source':'demo','request_id':'a'})['open']['status'],'DENIED')
        self.post('/api/execution/kill',{'source':'demo','enabled':False,'request_id':'u'})
        self.assertEqual(self.post('/api/execution/demo',{'source':'demo','request_id':'b'})['close']['status'],'PAPER_CLOSED')
    def test_assets_and_version(self):
        for route in ['/','/execution.js','/execution.css','/office_v015.js','/laboratorio']:
            with urlopen(self.base+route) as r:self.assertEqual(r.status,200)
        self.assertEqual(self.get('/health')['version'],'0.15')
    def test_setup_plan_explicitly_not_connected(self):
        data=self.get('/api/tradesyncer-plan')
        self.assertEqual(data['local']['groups'],[])
        self.assertEqual(len(data['demo']['groups'][0]['followers']),2)
        self.assertFalse(data['demo']['connected']);self.assertFalse(data['demo']['importable_into_tradesyncer'])
