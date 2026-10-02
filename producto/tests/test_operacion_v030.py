from contextlib import closing
import json, socket, sqlite3, tempfile, threading, unittest, zipfile
from pathlib import Path
from urllib.request import urlopen
from operacion import InstanceLock
from respaldo import snapshot
from restaurar import restore
from server_v031 import make_server

class OperationTests(unittest.TestCase):
    def test_lock_duplicate_and_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            with InstanceLock(tmp):
                with self.assertRaises(RuntimeError):
                    with InstanceLock(tmp): pass
            with InstanceLock(tmp): pass

    def test_busy_port_does_not_create_database(self):
        with tempfile.TemporaryDirectory() as tmp, socket.socket() as sock:
            sock.bind(('127.0.0.1',0)); sock.listen()
            path=Path(tmp)/'new'/'memory.db'
            with self.assertRaises(OSError): make_server(sock.getsockname()[1],path)
            self.assertFalse(path.parent.exists())

    def test_http_identity_state_and_paused_queue(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'memory.db'
            server=make_server(0,path,input_dir=Path(tmp)/'inputs')
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            base=f'http://127.0.0.1:{server.server_port}'
            try:
                def get(route):
                    with urlopen(base+route,timeout=20) as r: return json.load(r)
                info=get('/health')
                system=get('/api/system')
                self.assertEqual({k:v for k,v in info.items() if k!='btc_capture'},{k:v for k,v in system.items() if k!='btc_capture'})
                self.assertFalse(system['btc_capture']['execution_eligible'])
                self.assertEqual(info['version'],'0.31')
                self.assertEqual(info['memory_db'],str(path.resolve()))
                self.assertFalse(info['live_orders_enabled'])
                self.assertFalse(info['workers_enabled'])
                self.assertEqual(get('/api/state')['presentation']['version'],'0.31')
                self.assertFalse(get('/api/experiments')['running'])
                with urlopen(base+'/sistema') as r: self.assertIn(b'v0.31',r.read())
                with urlopen(base+'/') as r: self.assertIn(b'0.31',r.read())
            finally: server.shutdown();server.server_close();thread.join()

    def test_restore_roundtrip_and_refuse_existing_or_corruption(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'source';root.mkdir()
            (root/'VERSION.json').write_text('{"version":"0.30"}')
            with closing(sqlite3.connect(root/'test.db')) as db:
                db.execute('create table evidence (value text)')
                db.execute("insert into evidence values ('preserved')"); db.commit()
            archive=snapshot(root)
            restored=restore(archive,Path(tmp)/'restored')
            with closing(sqlite3.connect(restored/'test.db')) as db:
                self.assertEqual(db.execute('select value from evidence').fetchone()[0],'preserved')
            with self.assertRaises(ValueError): restore(archive,restored)
            bad=Path(tmp)/'bad.zip'
            with zipfile.ZipFile(archive) as original, zipfile.ZipFile(bad,'w') as z:
                for name in original.namelist():
                    z.writestr(name,b'corrupt' if name.endswith('test.db') else original.read(name))
            dest=Path(tmp)/'bad_restore'
            with self.assertRaises(ValueError): restore(bad,dest)
            self.assertFalse(dest.exists())

    def test_restore_refuses_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive=Path(tmp)/'bad.zip'
            with zipfile.ZipFile(archive,'w') as z: z.writestr('../escape','bad')
            with self.assertRaises(ValueError): restore(archive,Path(tmp)/'dest')
            self.assertFalse((Path(tmp)/'dest').exists())
