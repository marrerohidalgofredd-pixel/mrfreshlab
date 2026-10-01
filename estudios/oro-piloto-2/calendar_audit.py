"""Calendar QA only: explicit UTC intervals; never infer a holiday from absent bars."""
from datetime import datetime, timedelta, timezone


def utc(value):
    t = datetime.fromisoformat(value)
    if t.tzinfo is None or t.utcoffset() != timedelta(0):
        raise ValueError('Explicit UTC required')
    return t.astimezone(timezone.utc)


def classify(start, end, observed, closures, coverage):
    start, end = utc(start), utc(end)
    if end <= start or any(t.minute or t.second or t.microsecond for t in (start, end)):
        raise ValueError('Positive whole-hour range required')
    rows = [utc(t) for t in observed]
    if len(rows) != len(set(rows)) or rows != sorted(rows):
        raise ValueError('Duplicate or unordered bars')
    if any(t < start or t >= end or t.minute or t.second or t.microsecond for t in rows):
        raise ValueError('Bar outside range or not hour-aligned')

    def intervals(records):
        result = []
        for r in records:
            a, b = utc(r['start']), utc(r['end'])
            if a >= b or not r.get('source') or r.get('verified') not in (True, False):
                raise ValueError('Invalid calendar evidence')
            result.append((a, b, r))
        return result

    closed, checked = intervals(closures), intervals(coverage)
    present = set(rows)
    result = []
    t = start
    while t < end:
        finish = t + timedelta(hours=1)
        overlap = [(a, b, r) for a, b, r in closed if a < finish and b > t]
        fully_closed = any(a <= t and b >= finish for a, b, r in overlap)
        verified_closed = any(a <= t and b >= finish and r['verified'] for a, b, r in overlap)
        verified_day = any(a <= t and b >= finish and r['verified'] for a, b, r in checked)
        if overlap and not fully_closed:
            status = 'PARTIAL_SESSION_REVIEW'
        elif t in present:
            status = 'BAR_DURING_CLOSURE_REVIEW' if fully_closed else ('PRESENT' if verified_day else 'PRESENT_CALENDAR_UNVERIFIED')
        elif fully_closed:
            status = 'VERIFIED_CLOSURE' if verified_closed else 'COMPATIBLE_WITH_REGULAR_CLOSURE'
        else:
            status = 'MISSING_EXPECTED_BAR' if verified_day else 'UNKNOWN_CALENDAR'
        result.append({'start': t.isoformat(), 'present': t in present, 'status': status})
        t = finish
    return {'hours': result, 'execution_eligible': False, 'filled_bars': 0}
