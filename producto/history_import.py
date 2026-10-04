"""Reproducible Binance public monthly archive ingestion. No trading endpoints."""
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from research_lab import HOUR, SOURCE, validate
from temporal_validation import plan

BASE='https://data.binance.vision/data/spot/monthly/klines/BTCUSDT/1h/'
ROOT=Path(__file__).resolve().parent
DEST=ROOT/'data/history/BTCUSDT_1h_2022-09_2026-08'


def sha(data):return hashlib.sha256(data).hexdigest()


def parse_archive(raw,month):
    year,m=map(int,month.split('-'))
    start=int(datetime(year,m,1,tzinfo=timezone.utc).timestamp()*1000)
    end=int(datetime(year+(m==12),m%12+1,1,tzinfo=timezone.utc).timestamp()*1000)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        expected=f'BTCUSDT-1h-{month}.csv'
        if z.namelist()!=[expected] or z.testzip() is not None:raise ValueError('Archivo ZIP inesperado o corrupto')
        rows=list(csv.reader(io.StringIO(z.read(expected).decode('utf-8-sig'))))
    candles=[]
    for row in rows:
        if len(row)!=12:raise ValueError('Esquema CSV inesperado')
        opened,closed=int(row[0]),int(row[6])
        scale=1000 if year>=2025 else 1
        if opened%scale:raise ValueError('Precisión de apertura inesperada')
        timestamp=opened//scale
        if not opened <= closed < opened+HOUR*scale:raise ValueError('Cierre fuera del intervalo horario')
        candles.append(dict(time=timestamp,open=float(row[1]),high=float(row[2]),
                            low=float(row[3]),close=float(row[4]),volume=float(row[5])))
    audit(candles)
    if candles[0]['time']!=start or candles[-1]['time']+HOUR!=end:
        raise ValueError('Mes incompleto; no se rellenan huecos')
    return candles


def audit(candles):
    gaps=[]
    if not candles:raise ValueError('No hay velas')
    for i,b in enumerate(candles):
        if any(not math.isfinite(b[k]) for k in ('time','open','high','low','close','volume')):raise ValueError('Dato no finito')
        if b['time']%HOUR or (i and b['time']<=candles[i-1]['time']):raise ValueError('Duplicado o fecha inválida')
        if not 0<b['low']<=min(b['open'],b['close'])<=max(b['open'],b['close'])<=b['high'] or b['volume']<0:raise ValueError('OHLCV inválido')
        if i and b['time']!=candles[i-1]['time']+HOUR:
            gaps.append({'start':candles[i-1]['time']+HOUR,'end_exclusive':b['time'],'missing_bars':int((b['time']-candles[i-1]['time'])//HOUR-1)})
    return {'gaps':gaps,'missing_bars':sum(g['missing_bars'] for g in gaps),'duplicates':0,'invalid_ohlcv':0}


def fetch_month(month,dest):
    name=f'BTCUSDT-1h-{month}.zip';url=BASE+name
    rawdir=dest/'raw';rawdir.mkdir(parents=True,exist_ok=True)
    archive=rawdir/name;checksum=rawdir/(name+'.CHECKSUM')
    if not checksum.exists():checksum.write_bytes(urllib.request.urlopen(url+'.CHECKSUM',timeout=30).read())
    if not archive.exists():archive.write_bytes(urllib.request.urlopen(url,timeout=30).read())
    raw=archive.read_bytes(); expected=checksum.read_text().split()[0]
    if len(expected)!=64 or sha(raw)!=expected:raise ValueError('Checksum del proveedor no coincide: '+month)
    candles=parse_archive(raw,month)
    return candles,{'month':month,'url':url,'checksum_url':url+'.CHECKSUM','sha256':expected,
                    'candles':len(candles),'timestamp_unit':'microseconds' if month>='2025-01' else 'milliseconds'}


def compare_overlap(candles,old):
    index={b['time']:b for b in candles};overlap=0;changed=[]
    for bar in old:
        other=index.get(bar['time'])
        if other is not None:
            overlap+=1
            if any(bar[k]!=other[k] for k in ('open','high','low','close','volume')):changed.append(bar['time'])
    return {'old_candles':len(old),'overlapping_candles':overlap,
            'changed_candles':len(changed),'changed_times':changed,
            'final_usage':'reused','note':'Re-descargar datos no borra su uso previo en selección.'}


def build(dest=DEST, *, start_month='2022-09', end_month='2026-09', reuse=None):
    # End is exclusive; explicit ranges allow extending research without editing old releases.
    def ordinal(value):
        dt=datetime.strptime(value,'%Y-%m')
        if dt.strftime('%Y-%m')!=value:raise ValueError('Mes inválido')
        return dt.year*12+dt.month-1
    first,last=ordinal(start_month),ordinal(end_month)
    if not 1<=last-first<=120:raise ValueError('Rango requerido: 1–120 meses')
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    if (dest/'manifest.json').exists():raise ValueError('Entrega ya publicada; usar otra carpeta para una revisión')
    months=[f'{n//12:04d}-{n%12+1:02d}' for n in range(first,last)]
    def obtain(month):
        name=f'BTCUSDT-1h-{month}.zip'
        cached=Path(reuse) if reuse else None
        chosen=cached if cached and all((cached/'raw'/(name+suffix)).is_file() for suffix in ('','.CHECKSUM')) else dest
        bars,entry=fetch_month(month,chosen)
        entry['archive_directory']=str((chosen/'raw').resolve())
        entry['reused_archive']=chosen!=dest
        return bars,entry
    with ThreadPoolExecutor(max_workers=4) as pool:
        chunks=list(pool.map(obtain,months))
    candles=[bar for chunk,_ in chunks for bar in chunk];quality=audit(candles)
    try:schedule=plan(candles)
    except ValueError as exc:schedule={'status':'DATA_GAPS_BLOCKED','reason':str(exc),'windows':[],'folds':[]}
    overlap=compare_overlap(candles,json.loads(SOURCE.read_bytes()))
    normalized=json.dumps(candles,separators=(',',':'),allow_nan=False).encode()
    (dest/'candles.json').write_bytes(normalized)
    report={'version':'history-1','retrieved_at':datetime.now(timezone.utc).isoformat(),
            'instrument':'BTCUSDT / BINANCE SPOT / 1H','currency':'USDT','timezone':'UTC',
            'source_documentation':'https://github.com/binance/binance-public-data',
            'usage':'Public download for local research; documentation declares MIT; no redistribution licence independently reviewed',
            'normalized_sha256':sha(normalized),'candles':len(candles),'months':len(months),
            'integrity':{**quality,'monthly_checksums_verified':len(chunks)},
            'plan':schedule,'prior_use':overlap,'archives':[entry for _,entry in chunks],
            'approval':'NOT_APPROVED','final_usage':'reused',
            'limitations':['Ampliar historia no hace independiente el último año ya utilizado.',
                           'Sin backtest nuevo ni evaluación final; solo importación e integridad.',
                           'Volumen y precios son del mercado spot BTCUSDT; no datos de futuros, oro o índices.',
                           'Sin spreads bid/ask, comisiones personales, libro de órdenes o garantía de fills.']}
    (dest/'manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    return report


if __name__=='__main__':
    r=build();print(json.dumps({k:r[k] for k in ('candles','months','integrity','prior_use')},ensure_ascii=False))
