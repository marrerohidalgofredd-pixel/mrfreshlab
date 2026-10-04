"""Reproducible structural audit; absent hours remain unclassified, never filled."""
import csv
import hashlib
import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
START = datetime(2022, 9, 1, tzinfo=timezone.utc)
END = datetime(2022, 10, 1, tzinfo=timezone.utc)


def audit(symbol):
    if symbol not in ('USA500', 'USATECH'):
        raise ValueError('Unknown research instrument')
    sides, files, issues = {}, [], []
    for side in ('BID', 'ASK'):
        path = ROOT / 'raw' / f'{symbol}.IDX-USD_1Hour_{side}_2022-09-01_to_2022-09-30_Etc_UTC.csv'
        raw = path.read_bytes()
        files.append({'file': str(path.relative_to(ROOT)), 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)})
        with path.open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != ['Etc/UTC', 'Open', 'High', 'Low', 'Close', 'Volume']:
                raise ValueError('Unexpected schema')
            rows, previous = {}, None
            for line, row in enumerate(reader, 2):
                t = datetime.fromisoformat(row['Etc/UTC'])
                if t.utcoffset() != timedelta(0) or not START <= t < END or t.minute or t.second or t.microsecond:
                    raise ValueError(f'{side}:{line}: invalid timestamp')
                if previous is not None and t <= previous:
                    raise ValueError(f'{side}:{line}: duplicate or unordered timestamp')
                values = [Decimal(row[k]) for k in ('Open', 'High', 'Low', 'Close', 'Volume')]
                if not all(v.is_finite() for v in values):
                    raise ValueError(f'{side}:{line}: nonfinite value')
                o, h, l, c, v = values
                if not (0 < l <= min(o, c) <= max(o, c) <= h and v >= 0):
                    raise ValueError(f'{side}:{line}: invalid OHLCV')
                rows[t], previous = values, t
        if not rows:
            raise ValueError('Empty sample')
        sides[side] = rows
    bid, ask = sides['BID'], sides['ASK']
    if bid.keys() != ask.keys():
        issues.append('BID_ASK_TIMESTAMP_MISMATCH')
    crossed = sorted(t.isoformat() for t in bid.keys() & ask.keys() if any(ask[t][i] < bid[t][i] for i in range(4)))
    if crossed:
        issues.append('ASK_BELOW_BID_COMPONENT')
    expected = [START + timedelta(hours=i) for i in range(720)]
    return dict(study='indices-piloto-1', instrument=f'DUKASCOPY:{symbol}IDXUSD:1h:UTC',
                product='Indices CFD research quotes; not futures', retrieved_date='2026-10-04',
                source_url='https://widgets.dukascopy.com/en/historical-data-export', files=files,
                rows={s: len(r) for s, r in sides.items()}, structural_issues=issues, crossed_components=crossed,
                absent_hours_unclassified={s: [t.isoformat() for t in expected if t not in r] for s, r in sides.items()},
                zero_volume_rows={s: sum(v[4] == 0 for v in r.values()) for s, r in sides.items()},
                calendar_verified=False, costs_verified=False, product_model_verified=False,
                final_independent=False, paper_enabled=False, execution_eligible=False, live_enabled=False,
                limitations=['Absent hours include closures and possible gaps; historical calendar not verified.',
                             'OHLC side differences are not synchronized spreads.',
                             'Volume units, financing, lot sizes and executable model remain unverified.',
                             'Inspected sample is development/QA only. No profitability test.'])


if __name__ == '__main__':
    print(json.dumps({s: audit(s) for s in ('USA500', 'USATECH')}, ensure_ascii=False, indent=2))
