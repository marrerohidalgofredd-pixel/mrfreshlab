import json
from pathlib import Path
import tempfile
import threading
import unittest
import urllib.request
import urllib.error
from server_v025 import make_server


class TemporalServerTests(unittest.TestCase):
    def test_current_data_insufficient_html_json_and_host_guard(self):
        with tempfile.TemporaryDirectory() as temp:
            server=make_server(0,db_path=Path(temp)/'memory.db')
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            url=f'http://127.0.0.1:{server.server_port}'
            try:
                with urllib.request.urlopen(url+'/api/temporal-validation') as response:
                    report=json.load(response)
                self.assertEqual(report['status'],'EVIDENCIA_INSUFICIENTE')
                self.assertEqual(report['fold_results'],[])
                self.assertFalse(report['live_orders_enabled'])
                with urllib.request.urlopen(url+'/validacion') as response:
                    page=response.read().decode()
                self.assertIn('Evidencia insuficiente',page)
                self.assertIn('48 meses',page)
                request=urllib.request.Request(url+'/api/temporal-validation',headers={'Host':'untrusted.example'})
                with self.assertRaises(urllib.error.HTTPError) as caught: urllib.request.urlopen(request)
                self.assertEqual(caught.exception.code,403)
            finally:
                server.shutdown();thread.join();server.server_close()
