"""Compare November 2022 with a provisional regular summer schedule, not a certified calendar."""
import csv
import json
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'oro-piloto-2'))
from calendar_audit import classify

SOURCE = 'https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link/'
START = datetime(2022, 11, 1, tzinfo=timezone.utc)
END = datetime(2022, 12, 1, tzinfo=timezone.utc)


def report():
    closures = []
    t = START
    while t < END:
        # Hypothesis from current general summer schedule. No holiday inference.
        settlement = 21 if t < datetime(2022, 11, 6, tzinfo=timezone.utc) else 22
        closed = t.weekday() == 5 or (t.weekday() == 6 and t.hour < settlement + 1) or (t.weekday() == 4 and t.hour >= settlement) or (t.weekday() < 4 and t.hour == settlement)
        if closed:
            closures.append({'start': t.isoformat(), 'end': (t + timedelta(hours=1)).isoformat(),
                             'source': SOURCE, 'verified': False})
        t += timedelta(hours=1)
    results = {}
    for side in ('BID', 'ASK'):
        with (ROOT / 'raw' / f'XAU-USD_1Hour_{side}_2022-11-01_to_2022-11-30_Etc_UTC.csv').open() as stream:
            timestamps = [row['Etc/UTC'] for row in csv.DictReader(stream)]
        out = classify(START.isoformat(), END.isoformat(), timestamps, closures, [])
        out['counts'] = dict(Counter(r['status'] for r in out['hours']))
        out['unexplained_absences'] = [r['start'] for r in out['hours'] if r['status'] == 'UNKNOWN_CALENDAR']
        out['holiday_caution'] = 'DST change date verified by provider Nov 4 notice; regular closures still provisional; special holiday hours unresolved.'
        results[side] = out
    return {'status': 'HISTORICAL_CALENDAR_UNVERIFIED', 'source': SOURCE, 'coverage': [],
            'closures_provisional': closures, 'results': results, 'execution_eligible': False}


if __name__ == '__main__':
    print(json.dumps(report(), indent=2))
