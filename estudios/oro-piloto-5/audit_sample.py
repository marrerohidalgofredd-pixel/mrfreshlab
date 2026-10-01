"""Read-only structural audit of the saved hourly Dukascopy sample; no backtest."""
import csv
import hashlib
import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
START = datetime(2022, 11, 1, tzinfo=timezone.utc)
END = datetime(2022, 12, 1, tzinfo=timezone.utc)


def audit():
    sides, files, issues = {}, [], []
    for side in ('BID', 'ASK'):
        path = ROOT / 'raw' / f'XAU-USD_1Hour_{side}_2022-11-01_to_2022-11-30_Etc_UTC.csv'
        data = path.read_bytes()
        files.append({'file': str(path.relative_to(ROOT)), 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)})
        with path.open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != ['Etc/UTC', 'Open', 'High', 'Low', 'Close', 'Volume']:
                raise ValueError('Unexpected CSV schema')
            rows, previous = {}, None
            for line, row in enumerate(reader, 2):
                stamp = datetime.fromisoformat(row['Etc/UTC'])
                values = {k: Decimal(row[k]) for k in ('Open', 'High', 'Low', 'Close', 'Volume')}
                if stamp.utcoffset() != timedelta(0) or not START <= stamp < END or stamp.minute or stamp.second or stamp.microsecond:
                    raise ValueError(f'{side}:{line}: unexpected timestamp')
                if stamp in rows or (previous is not None and stamp <= previous):
                    raise ValueError(f'{side}:{line}: duplicate or unordered timestamp')
                if not all(v.is_finite() for v in values.values()):
                    raise ValueError(f'{side}:{line}: nonfinite values')
                o, h, l, c, v = (values[k] for k in ('Open', 'High', 'Low', 'Close', 'Volume'))
                if not (0 < l <= min(o, c) <= max(o, c) <= h and v >= 0):
                    raise ValueError(f'{side}:{line}: invalid OHLCV')
                rows[stamp], previous = values, stamp
        if not rows:
            raise ValueError(f'{side}: empty file')
        sides[side] = rows
    bid, ask = sides['BID'], sides['ASK']
    if bid.keys() != ask.keys():
        issues.append('BID_ASK_TIMESTAMP_MISMATCH')
    crossed = [t.isoformat() for t in bid.keys() & ask.keys()
               if any(ask[t][k] < bid[t][k] for k in ('Open', 'High', 'Low', 'Close'))]
    if crossed:
        issues.append('ASK_BELOW_BID_COMPONENT')
    expected = [START + timedelta(hours=i) for i in range(int((END - START).total_seconds() // 3600))]
    return {
        'study_version': 'oro-piloto-5', 'instrument': 'Dukascopy XAU/USD research quotes',
        'source_url': 'https://widgets.dukascopy.com/en/historical-data-export',
        'retrieved_date': '2026-10-01', 'files': files, 'structural_issues': issues,
        'rows': {s: len(r) for s, r in sides.items()},
        'zero_volume_rows': {s: [t.isoformat() for t, r in rows.items() if r['Volume'] == 0] for s, rows in sides.items()},
        'absent_hours_unclassified': {s: [t.isoformat() for t in expected if t not in rows] for s, rows in sides.items()},
        'crossed_components': crossed,
        'execution_eligible': False, 'paper_enabled': False, 'live_enabled': False,
        'limitations': ['Calendar and volume units not verified', 'OHLC side differences are not synchronized tick spreads',
                        'Sample already inspected: development/QA only, never an untouched final set',
                        'No cost, lot, financing or executable instrument model; no profitability test'],
    }


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2, ensure_ascii=False))
