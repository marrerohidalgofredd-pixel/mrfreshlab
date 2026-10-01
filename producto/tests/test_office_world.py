import copy, json, tempfile, threading, unittest
from pathlib import Path
from urllib.request import urlopen
from office_world import world_state
from server_v016 import make_server

def base():return {'presentation':{'source':'LOCAL_RESEARCH'},'departments':[{'key':'macro','label':'Macro'}],
 'research':{'analyses':{'macro':{'status':'missing','files':['macro.json'],'detail':'Sin datos'}}},
 'memory_network':{},'council':{'quorum':0,'quorum_required':5},'execution':{'account_config':[]}}

class OfficeWorldTests(unittest.TestCase):
    def test_empty_office_preserves_reserved_rooms(self):
        w=world_state(base(),lab_available=True)
        self.assertEqual(w['occupied_desks'],0);self.assertEqual(w['equipped_rooms'],2)
        self.assertEqual(len(w['rooms']),10)
        for r in w['rooms']:
            if r['id'] not in ('memoria','laboratorio'):self.assertFalse(r['ready'])
    def test_valid_report_equips_and_invalid_report_retracts(self):
        s=base();s['research']['analyses']['macro']['status']='ready'
        self.assertTrue(world_state(s)['staff'][0]['occupied'])
        s['research']['analyses']['macro']['status']='invalid'
        self.assertFalse(world_state(s)['staff'][0]['occupied'])
    def test_synthetic_reports_never_unlock_local_staff(self):
        s=base();s['presentation']['source']='DEMO_SYNTHETIC';s['research']['analyses']['macro']['status']='ready'
        self.assertFalse(world_state(s)['staff'][0]['occupied'])
    def test_future_rooms_cannot_be_unlocked_by_data(self):
        s=base();s['treasury']={'ready':True};s['brokers']={'connected':True}
        w=world_state(s)
        for r in w['rooms']:
            if r['activation']=='requires_future_implementation':self.assertFalse(r['ready'])
    def test_read_only_mapping_and_configured_paper_accounts(self):
        s=base();s['execution']['account_config']=[{'enabled':True}];before=copy.deepcopy(s)
        w=world_state(s);self.assertEqual(s,before)
        self.assertTrue(next(r for r in w['rooms'] if r['id']=='ejecucion')['ready'])
        self.assertFalse(w['preview_changes_backend'])
    def test_quorum_equips_committee_but_does_not_authorize_execution(self):
        s=base();s['council']['quorum']=5
        w=world_state(s);self.assertTrue(next(r for r in w['rooms'] if r['id']=='consejo')['ready'])
        self.assertFalse(next(r for r in w['rooms'] if r['id']=='ejecucion')['ready'])

class OfficeWorldServerTests(unittest.TestCase):
    def test_routes_world_and_original_panels(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);server=make_server(0,p/'memory.db',input_dir=p/'inputs');thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                base=f'http://127.0.0.1:{server.server_port}'
                for route in ['/','/panel','/office_world.js','/office_world.css','/vendor/three.module.js','/vendor/three.core.js','/laboratorio']:
                    with urlopen(base+route) as r:self.assertEqual(r.status,200)
                with urlopen(base+'/api/state') as r:s=json.load(r)
                self.assertEqual(s['presentation']['version'],'0.16');self.assertEqual(s['office_world']['occupied_desks'],0)
                self.assertEqual(len(s['office_world']['staff']),10);self.assertEqual(s['council']['decision'],'NO_TRADE')
                self.assertFalse(s['execution']['live_orders_enabled'])
            finally:server.shutdown();server.server_close();thread.join()
