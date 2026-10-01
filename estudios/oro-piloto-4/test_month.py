import unittest
from audit_sample import audit
from calendar_report import report

class OctoberTests(unittest.TestCase):
    def test_structure(self):
        a=audit()
        self.assertEqual(a['rows'], {'BID':485,'ASK':485})
        self.assertFalse(a['structural_issues'])
        self.assertFalse(a['crossed_components'])
    def test_all_hours_accounted(self):
        for r in report()['results'].values():
            self.assertEqual(len(r['hours']),744)
            self.assertEqual(r['counts'],{'COMPATIBLE_WITH_REGULAR_CLOSURE':259,'PRESENT_CALENDAR_UNVERIFIED':485})
            self.assertEqual(r['filled_bars'],0)
    def test_last_day_not_shifted(self):
        for r in report()['results'].values():
            by_time={h['start']:h for h in r['hours']}
            self.assertFalse(by_time['2022-10-31T21:00:00+00:00']['present'])
            self.assertTrue(by_time['2022-10-31T22:00:00+00:00']['present'])
    def test_calendar_not_promoted(self):
        self.assertFalse(report()['coverage'])
        self.assertFalse(report()['execution_eligible'])
        self.assertFalse(audit()['execution_eligible'])

if __name__=='__main__':unittest.main()
