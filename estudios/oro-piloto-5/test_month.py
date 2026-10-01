import unittest
from audit_sample import audit
from calendar_report import report

class NovemberTests(unittest.TestCase):
    def test_structure(self):
        a=audit()
        self.assertEqual(a['rows'],{'BID':500,'ASK':500})
        self.assertFalse(a['structural_issues'])
        self.assertFalse(a['crossed_components'])
    def test_accounting(self):
        for r in report()['results'].values():
            self.assertEqual(len(r['hours']),720)
            self.assertEqual(r['counts'],{'PRESENT_CALENDAR_UNVERIFIED':500,'COMPATIBLE_WITH_REGULAR_CLOSURE':215,'UNKNOWN_CALENDAR':5})
            self.assertEqual(r['filled_bars'],0)
    def test_dst_observed(self):
        for r in report()['results'].values():
            h={x['start']:x for x in r['hours']}
            for day,closed,opened in [('03',21,22),('07',22,23)]:
                self.assertFalse(h[f'2022-11-{day}T{closed}:00:00+00:00']['present'])
                self.assertTrue(h[f'2022-11-{day}T{opened}:00:00+00:00']['present'])
    def test_special_days_not_excused(self):
        for r in report()['results'].values():
            self.assertEqual(r['unexplained_absences'],[f'2022-11-{d}T{h}:00:00+00:00' for d,h in [('24',20),('24',21),('25',19),('25',20),('25',21)]])
        self.assertFalse(report()['execution_eligible'])
        self.assertFalse(report()['coverage'])

if __name__=='__main__':unittest.main()
