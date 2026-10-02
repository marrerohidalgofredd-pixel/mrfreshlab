import tempfile,unittest
from pathlib import Path
from btc_capture import Capture,STEP

def bar(t,close='10'):
    return [t,'10','12','8',close,'2',t+STEP-1,'20',1,'1','10','0']

class CaptureTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/'btc.db';self.c=Capture(self.path)
    def tearDown(self):self.tmp.cleanup()
    def test_duplicate_restart_and_stale(self):
        self.c.ingest([bar(0),bar(STEP)],120001,120001)
        other=Capture(self.path)
        self.assertEqual(other.ingest([bar(STEP)],120002,120002)['inserted'],0)
        self.assertEqual(other.snapshot(220003)['status'],'STALE')
        self.assertFalse(other.snapshot(120002)['execution_eligible'])
    def test_correction_rolls_back_batch(self):
        self.c.ingest([bar(0)],60001,60001)
        with self.assertRaisesRegex(ValueError,'CORRECTION'):self.c.ingest([bar(0,'11'),bar(STEP)],120001,120001)
        self.assertEqual(self.c.snapshot(60001)['bars'],1)
    def test_gap_and_invalid_numbers(self):
        for rows in ([bar(0),bar(2*STEP)],[bar(0,'NaN')],[bar(0,'20')]):
            with self.assertRaises(ValueError):self.c.ingest(rows,180001,180001)
        self.assertEqual(self.c.snapshot(180001)['bars'],0)
    def test_open_bar_not_saved(self):
        result=self.c.ingest([bar(0),bar(STEP)],90000,90000)
        self.assertEqual(result['bars'],1)
    def test_disconnect_reconnect_uses_persistent_cursor(self):
        self.c.ingest([bar(0)],60001,60001)
        def fail(*a):raise OSError('offline')
        self.assertEqual(self.c.poll(fail,lambda:120001)['status'],'BLOCKED')
        requests=[]
        def fetch(route,params=None):
            requests.append((route,params))
            return {'serverTime':120001} if route=='time' else [bar(0),bar(STEP)]
        result=Capture(self.path).poll(fetch,lambda:120001)
        self.assertEqual(result['bars'],2);self.assertEqual(result['status'],'FRESH')
        self.assertEqual(requests[1][1]['startTime'],0)
    def test_clock_blocks_before_fetching_bars(self):
        calls=[]
        def fetch(route,params=None):calls.append(route);return {'serverTime':1}
        self.assertEqual(self.c.poll(fetch,lambda:100000)['status'],'BLOCKED')
        self.assertEqual(calls,['time'])
    def test_catching_up_not_fresh(self):
        self.assertEqual(self.c.ingest([bar(0)],300000,300000)['status'],'CATCHING_UP')
