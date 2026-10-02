import json, tempfile, unittest, threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from unittest.mock import patch
from finzon_context import FinzonContext, CodexReadClient, observation, encode, PUBLIC_TOOLS
from server_v031 import make_server

class FinzonTests(unittest.TestCase):
    def test_write_tool_rejected_before_transport(self):
        client=CodexReadClient()
        with self.assertRaises(ValueError):client.call('finzon_create_price_alert',{})
        with self.assertRaises(ValueError):observation('finzon_get_portfolio',{}, {})

    def test_bad_payloads_and_limit_are_not_observations(self):
        for value in ({'isError':True,'structuredContent':{'message':'failure'}},{'structuredContent':{'error':'bad'}},{'structuredContent':{'x':float('nan')}},{'structuredContent':{}},{'content':[]}):
            with self.assertRaises((ValueError,TypeError)):observation(PUBLIC_TOOLS[0],{},value)
        with self.assertRaisesRegex(ValueError,'PLAN_REQUIRED'):
            observation(PUBLIC_TOOLS[0],{}, {'isError':True,'content':[{'type':'text','text':'{"error":"PLAN_REQUIRED","message":"deposit now"}'}]})

    def test_source_time_never_inferred_and_future_candle_flagged(self):
        received='2026-10-02T00:00:00+00:00'
        stamp=datetime(2026,10,3,tzinfo=timezone.utc).timestamp()*1000
        r=observation('finzon_get_market_snapshot',{'market':'BTC'},{'structuredContent':{'candles':[{'t':stamp,'T':stamp+300000}]}},received)
        self.assertIsNone(r['source_time']);self.assertIn('FUTURE_CANDLE_OPEN',r['quality_flags'])
        self.assertFalse(r['live_orders_enabled'])

    def test_cache_staleness_and_failure_preserve_original(self):
        class Failure:
            def __enter__(self):raise RuntimeError('unavailable')
            def __exit__(self,*a):pass
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'context.json'
            r=observation(PUBLIC_TOOLS[0],{}, {'structuredContent':{'markets':[]}},(datetime.now(timezone.utc)-timedelta(hours=1)).isoformat())
            p.write_text(encode({'status':'COLLECTED','records':{'old':r},'errors':[]}),encoding='utf-8')
            c=FinzonContext(p,Failure);c.collect();s=c.snapshot()
            self.assertEqual(s['status'],'FAILED');self.assertEqual(s['records']['old']['source_hash'],r['source_hash'])
            self.assertEqual(s['records']['old']['cache_state'],'STALE_OR_INVALID')

    def test_partial_collection_stops_at_limit(self):
        class Fake:
            calls=0
            def __enter__(self):return self
            def __exit__(self,*a):pass
            def call(self,*a):
                self.calls+=1
                return {'structuredContent':{'markets':[]}} if self.calls==1 else {'structuredContent':{'error':'PLAN_REQUIRED'},'isError':True}
        with tempfile.TemporaryDirectory() as tmp:
            c=FinzonContext(Path(tmp)/'context.json',Fake);c.collect();s=c.snapshot()
            self.assertEqual(s['status'],'PARTIAL');self.assertEqual(list(s['records']),['btc_catalog'])
            self.assertIn('PLAN_REQUIRED',s['errors'][0])

    def test_http_no_network_on_get_and_protected_refresh(self):
        with tempfile.TemporaryDirectory() as tmp:
            server=make_server(0,Path(tmp)/'memory.db',input_dir=Path(tmp)/'inputs')
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            base=f'http://127.0.0.1:{server.server_port}'
            try:
                with patch.object(server.finzon_context,'start',return_value={'status':'STARTED'}) as start:
                    with urlopen(base+'/api/finzon') as response:self.assertEqual(json.load(response)['status'],'NOT_COLLECTED')
                    start.assert_not_called()
                    body=b'{"source":"local"}'
                    with self.assertRaises(HTTPError) as e:urlopen(Request(base+'/api/finzon/refresh',data=body,headers={'Content-Type':'application/json'}))
                    self.assertEqual(e.exception.code,403)
                    with urlopen(base+'/api/execution') as response:token=json.load(response)['csrf_token']
                    headers={'Content-Type':'application/json','X-MRFRESH-Token':token,'Origin':base}
                    with urlopen(Request(base+'/api/finzon/refresh',data=body,headers=headers)) as response:self.assertEqual(json.load(response)['status'],'STARTED')
                    start.assert_called_once()
                    headers['Origin']='https://other.invalid'
                    with self.assertRaises(HTTPError) as e:urlopen(Request(base+'/api/finzon/refresh',data=body,headers=headers))
                    self.assertEqual(e.exception.code,403)
            finally:server.shutdown();server.server_close();thread.join()

if __name__=='__main__':unittest.main()
