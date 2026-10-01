import csv,io,json,tempfile,unittest,zipfile
from datetime import datetime,timezone
from pathlib import Path
from history_import import parse_archive,audit,compare_overlap,fetch_month
from test_temporal_validation import bars

def archive(month='2025-02',missing=False,bad_close=False):
    y,m=map(int,month.split('-'));scale=1000 if y>=2025 else 1
    start=int(datetime(y,m,1,tzinfo=timezone.utc).timestamp()*1000)
    end=int(datetime(y+(m==12),m%12+1,1,tzinfo=timezone.utc).timestamp()*1000)
    csvfile=io.StringIO();w=csv.writer(csvfile)
    for i,t in enumerate(range(start,end,3600000)):
        if missing and i==50:continue
        close=t*scale+3600000*scale-1
        if bad_close and i==0:close=(t+3600000)*scale
        w.writerow([t*scale,100,102,99,101,10,close,1000,1,5,500,0])
    raw=io.BytesIO()
    with zipfile.ZipFile(raw,'w') as z:z.writestr('BTCUSDT-1h-'+month+'.csv',csvfile.getvalue())
    return raw.getvalue()

class HistoryTests(unittest.TestCase):
    def test_milliseconds_and_microseconds(self):
        for month in ('2024-02','2025-02'):
            r=parse_archive(archive(month),month)
            self.assertEqual(r[1]['time']-r[0]['time'],3600000)
            self.assertEqual(audit(r)['missing_bars'],0)
    def test_gap_kept_not_filled(self):
        r=parse_archive(archive(missing=True),'2025-02')
        self.assertEqual(len(r),671)
        self.assertEqual(audit(r)['missing_bars'],1)
    def test_invalid_close_rejected(self):
        with self.assertRaises(ValueError):parse_archive(archive(bad_close=True),'2025-02')
    def test_duplicate_nonfinite_and_invalid_ohlc(self):
        for mutate in (lambda b:b.insert(3,b[3]),lambda b:b[3].update(close=float('nan')),lambda b:b[3].update(low=999)):
            r=bars();mutate(r)
            with self.assertRaises(ValueError):audit(r)
    def test_checksum_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'raw';p.mkdir();name='BTCUSDT-1h-2025-02.zip'
            (p/name).write_bytes(archive());(p/(name+'.CHECKSUM')).write_text('0'*64+' '+name)
            with self.assertRaises(ValueError):fetch_month('2025-02',Path(d))
    def test_old_data_overlap_records_changes_and_prior_use(self):
        a=bars();b=json.loads(json.dumps(a));b[0]['volume']=20
        result=compare_overlap(a,b)
        self.assertEqual(result['changed_candles'],1)
        self.assertEqual(result['final_usage'],'reused')
