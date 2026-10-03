import unittest,tempfile,io,hashlib,json
from unittest.mock import patch
from pathlib import Path
from urllib.error import HTTPError,URLError
from btc_capture import Capture
from btc_supervisor import run_session,instrument,ArchiveTransport

def metadata():
    return {'symbols':[{'symbol':'BTCUSDT','baseAsset':'BTC','quoteAsset':'USDT','status':'TRADING','isSpotTradingAllowed':True,'filters':[{'filterType':'PRICE_FILTER','minPrice':'0','maxPrice':'1000000','tickSize':'0.01'},{'filterType':'LOT_SIZE','minQty':'0.00001','maxQty':'100','stepSize':'0.00001'},{'filterType':'NOTIONAL','minNotional':'5'}]}]}

class SupervisorTests(unittest.TestCase):
    def test_malformed_shapes_and_timestamp_rejected(self):
        for source in (None, [], {'symbols':None}, {'symbols':{}}, {'symbols':[None]}):
            with self.subTest(source=source), self.assertRaises(ValueError):instrument(source,123)
        for received in (None,True,-1,'123',float('nan')):
            with self.subTest(received=received), self.assertRaises(ValueError):instrument(metadata(),received)
        for filters in (None,{},[None],[{}],[{'filterType':[]}],[{'filterType':''}]):
            source=metadata();source['symbols'][0]['filters']=filters
            with self.subTest(filters=filters), self.assertRaises(ValueError):instrument(source,123)
    def test_duplicate_filter_cannot_silently_replace_original(self):
        source=metadata();items=source['symbols'][0]['filters']
        items.append({**items[1],'minQty':'0'})
        with self.assertRaisesRegex(ValueError,'Duplicate'):instrument(source,123)
    def test_non_numeric_or_non_finite_limits_rejected(self):
        for value in (True,None,{},'oops','NaN','Infinity','-1','1'*101):
            for index,key in ((0,'tickSize'),(1,'stepSize'),(2,'minNotional')):
                source=metadata();source['symbols'][0]['filters'][index][key]=value
                with self.subTest(value=value,key=key), self.assertRaises(ValueError):instrument(source,123)
    def test_inverted_bounds_rejected(self):
        for index,minimum,maximum in ((0,'minPrice','maxPrice'),(1,'minQty','maxQty'),(2,'minNotional','maxNotional')):
            source=metadata();source['symbols'][0]['filters'][index].update({minimum:'10',maximum:'5'})
            with self.subTest(index=index), self.assertRaisesRegex(ValueError,'Contradictory'):instrument(source,123)
    def test_disabled_rules_and_unknown_filters_do_not_authorize_execution(self):
        source=metadata();items=source['symbols'][0]['filters']
        items[0].update(minPrice='0',maxPrice='0',tickSize='0')
        items.append({'filterType':'FUTURE_RULE','value':'preserved'})
        result=instrument(source,123)
        self.assertEqual(result['filters']['FUTURE_RULE']['value'],'preserved')
        self.assertEqual(result['filters']['PRICE_FILTER']['tickSize'],'0')
        self.assertFalse(result['execution_eligible']);self.assertIsNone(result['account_eligibility'])
    def test_instrument_preserves_filters_unknown_fees(self):
        result=instrument(metadata(),123)
        self.assertEqual(result['filters']['PRICE_FILTER']['tickSize'],'0.01')
        self.assertIsNone(result['fees']);self.assertFalse(result['execution_eligible'])
    def test_wrong_instrument_or_bad_filter_rejected(self):
        for key,value in [('symbol','ETHUSDT'),('status','BREAK'),('isSpotTradingAllowed',False)]:
            source=metadata();source['symbols'][0][key]=value
            with self.assertRaises(ValueError):instrument(source,123)
        source=metadata();source['symbols'][0]['filters'][0]['tickSize']='NaN'
        with self.assertRaises(ValueError):instrument(source,123)
    def test_network_failures_bounded_backoff(self):
        with tempfile.TemporaryDirectory() as tmp:
            capture=Capture(Path(tmp)/'db');delays=[]
            def fail(*args):raise URLError('offline')
            result=run_session(capture,fail,cycles=20,wait=lambda seconds:delays.append(seconds),clock=lambda:120001)
            self.assertEqual(result['attempts'],3);self.assertEqual(delays,[120,240])
            self.assertEqual(result['reason'],'STOPPED_ON_ERROR')
    def test_429_retry_after_and_403_no_retry(self):
        for code,headers,expected in [(429,{'Retry-After':'350'},[350,350]),(403,{},[]),(418,{},[])]:
            with tempfile.TemporaryDirectory() as tmp:
                delays=[]
                def fail(*args):raise HTTPError('https://data-api.binance.vision',code,'blocked',headers,None)
                result=run_session(Capture(Path(tmp)/'db'),fail,cycles=3,wait=lambda seconds:delays.append(seconds),clock=lambda:120001)
                self.assertEqual(delays,expected);self.assertEqual(result['last']['status'],'BLOCKED')
    def test_invalid_data_stops_without_retry(self):
        with tempfile.TemporaryDirectory() as tmp:
            def fetch(route,params=None):return {'serverTime':120001} if route=='time' else []
            result=run_session(Capture(Path(tmp)/'db'),fetch,cycles=10,wait=lambda _:self.fail('Should not wait'),clock=lambda:120001)
            self.assertEqual(result['attempts'],1)
    def test_stop_interrupts_wait(self):
        class Fake:
            def poll(self,*args):return {'status':'FRESH'}
        result=run_session(Fake(),None,cycles=20,wait=lambda _:True)
        self.assertEqual(result['reason'],'STOP_REQUESTED');self.assertEqual(result['attempts'],1)
    def test_limits_rejected_before_requests(self):
        with self.assertRaises(ValueError):run_session(None,None,cycles=0)
        with self.assertRaises(ValueError):run_session(None,None,interval=1)
    def test_raw_bytes_and_receipt_preserved(self):
        raw=b'{ "serverTime" : 123 }'
        with tempfile.TemporaryDirectory() as tmp:
            transport=ArchiveTransport(tmp)
            with patch('btc_supervisor.urlopen',return_value=io.BytesIO(raw)):
                self.assertEqual(transport('time'),{'serverTime':123})
            digest=hashlib.sha256(raw).hexdigest()
            self.assertEqual((Path(tmp)/(digest+'.json')).read_bytes(),raw)
            receipt=json.loads((Path(tmp)/'receipts.jsonl').read_text())
            self.assertEqual(receipt['sha256'],digest)
            with self.assertRaises(ValueError):transport('order')
    def test_clock_jump_stops_session(self):
        moments=iter([0,86_400_000,86_400_000])
        result=run_session(None,None,clock=lambda:next(moments))
        self.assertEqual(result['attempts'],0)
        self.assertEqual(result['reason'],'SESSION_CLOCK_OR_MAX_DURATION')
        self.assertEqual(result['state'],'STOPPED')
