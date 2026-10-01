import json
from pathlib import Path
import tempfile
import threading
import unittest
import urllib.request
import urllib.error
from server_v026 import make_server


class CampaignServerTests(unittest.TestCase):
    def test_creation_persists_local_only_and_requires_token(self):
        with tempfile.TemporaryDirectory() as tmp:
            server=make_server(0,db_path=Path(tmp)/'memory.db')
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            url=f'http://127.0.0.1:{server.server_port}'
            try:
                with urllib.request.urlopen(url+'/api/execution') as r:token=json.load(r)['csrf_token']
                def post(source,token):
                    return urllib.request.urlopen(urllib.request.Request(url+'/api/campaigns/create',
                        data=json.dumps({'source':source,'title':'Current BTC'}).encode(),
                        headers={'Content-Type':'application/json','X-MRFRESH-Token':token}))
                for source,credential in [('local','wrong'),('demo',token)]:
                    with self.assertRaises(urllib.error.HTTPError):post(source,credential)
                with post('local',token) as r:c=json.load(r)['campaigns'][0]
                self.assertEqual(c['status'],'INSUFFICIENT');self.assertEqual(c['manifest']['budget'],12)
                self.assertEqual(c['manifest']['final_usage'],'reused')
                self.assertNotIn('dataset',c)
                with urllib.request.urlopen(url+'/api/campaigns') as r: saved=json.load(r)
                self.assertEqual(saved['campaigns'][0]['id'],c['id'])
                self.assertFalse(saved['live_orders_enabled'])
                with urllib.request.urlopen(url+'/campanas') as r:self.assertIn('Registro de campañas',r.read().decode())
            finally:
                server.shutdown();thread.join();server.server_close()
