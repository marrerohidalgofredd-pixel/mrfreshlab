import unittest
from audit_sample import audit
from calendar_report import report


class SeptemberAuditTests(unittest.TestCase):
    def test_originals_structurally_consistent(self):
        r = audit()
        self.assertEqual(r['rows'], {'BID':502,'ASK':502})
        self.assertFalse(r['structural_issues'])
        self.assertFalse(r['crossed_components'])

    def test_hour_accounting(self):
        for r in report()['results'].values():
            self.assertEqual(len(r['hours']), 720)
            self.assertEqual(r['counts'], {'PRESENT_CALENDAR_UNVERIFIED':502,
                                          'COMPATIBLE_WITH_REGULAR_CLOSURE':216,'UNKNOWN_CALENDAR':2})
            self.assertEqual(r['filled_bars'], 0)

    def test_holiday_not_silently_excused(self):
        for r in report()['results'].values():
            self.assertEqual(r['unexplained_absences'], ['2022-09-05T19:00:00+00:00','2022-09-05T20:00:00+00:00'])
            for hour in (17,18):
                row = next(x for x in r['hours'] if x['start']==f'2022-09-05T{hour}:00:00+00:00')
                self.assertTrue(row['present'])

    def test_month_never_execution_eligible(self):
        self.assertFalse(audit()['execution_eligible'])
        r = report()
        self.assertFalse(r['execution_eligible'])
        self.assertFalse(r['coverage'])


if __name__ == '__main__': unittest.main()
