import unittest
from calendar_audit import classify

S, E = '2026-09-21T20:00:00+00:00', '2026-09-21T23:00:00+00:00'
C = {'start':'2026-09-21T21:00:00+00:00','end':'2026-09-21T22:00:00+00:00','source':'test fixture','verified':True}


class CalendarTests(unittest.TestCase):
    def statuses(self, rows=(), closures=(), coverage=()):
        return [r['status'] for r in classify(S,E,rows,closures,coverage)['hours']]

    def test_unknown_never_silently_open(self):
        self.assertEqual(self.statuses(), ['UNKNOWN_CALENDAR']*3)

    def test_half_open_closure(self):
        self.assertEqual(self.statuses(closures=[C]), ['UNKNOWN_CALENDAR','VERIFIED_CLOSURE','UNKNOWN_CALENDAR'])

    def test_provisional_not_verified(self):
        self.assertEqual(self.statuses(closures=[dict(C,verified=False)])[1], 'COMPATIBLE_WITH_REGULAR_CLOSURE')

    def test_missing_only_with_verified_coverage(self):
        cover=dict(C,start=S,end=E)
        self.assertEqual(self.statuses(closures=[C],coverage=[cover]), ['MISSING_EXPECTED_BAR','VERIFIED_CLOSURE','MISSING_EXPECTED_BAR'])

    def test_partial_bar_never_full_closure(self):
        self.assertEqual(self.statuses(closures=[dict(C,start='2026-09-21T21:30:00+00:00')])[1], 'PARTIAL_SESSION_REVIEW')

    def test_bar_in_closure_not_discarded(self):
        self.assertEqual(self.statuses([C['start']],[C])[1], 'BAR_DURING_CLOSURE_REVIEW')

    def test_bad_time_and_duplicate(self):
        for rows in ([S,S], ['2026-09-21T20:00:00'], [E]):
            with self.assertRaises(ValueError): self.statuses(rows)

    def test_explicit_utc_seasons(self):
        # No machine timezone or guessed European DST enters the calculation.
        for month,hour in ((1,22),(7,21)):
            a=f'2026-{month:02}-12T{hour}:00:00+00:00'
            b=f'2026-{month:02}-12T{hour+1}:00:00+00:00'
            out=classify(a,b,[],[dict(C,start=a,end=b)],[])
            self.assertEqual(out['hours'][0]['status'],'VERIFIED_CLOSURE')
            self.assertFalse(out['execution_eligible'])


if __name__ == '__main__': unittest.main()
