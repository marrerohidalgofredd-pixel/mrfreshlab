import sqlite3
from contextlib import closing
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from paper_reservations import initialize, reserve, cancel, status


class ReservationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'test.db'
        initialize(self.path, 'synthetic-book')

    def test_persistence_and_exact_retry(self):
        reserve(self.path, 'a', 50, 500)
        self.assertEqual(status(self.path)['reserved_risk_cents'], 50)
        self.assertFalse(reserve(self.path, 'a', 50, 500)['changed'])
        with self.assertRaises(ValueError): reserve(self.path, 'a', 49, 500)
        self.assertEqual(status(self.path)['reserved_cash_cents'], 500)

    def test_competing_connections_cannot_overspend(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda i: reserve(self.path, str(i), 50, 100), range(20)))
        self.assertEqual(sum(r['state'] == 'RESERVED' for r in results), 10)
        self.assertEqual(status(self.path)['available_risk_cents'], 0)

    def test_cash_limit_independent_of_risk(self):
        reserve(self.path, 'a', 1, 5000)
        self.assertEqual(reserve(self.path, 'b', 1, 1)['state'], 'BLOCKED')
        self.assertEqual(status(self.path)['reserved_risk_cents'], 1)

    def test_cancellation_is_idempotent_and_id_cannot_reopen(self):
        reserve(self.path, 'a', 50, 500)
        self.assertTrue(cancel(self.path, 'a')['changed'])
        self.assertFalse(cancel(self.path, 'a')['changed'])
        self.assertEqual(reserve(self.path, 'a', 50, 500)['state'], 'CANCELLED')
        self.assertEqual(status(self.path)['reserved_cash_cents'], 0)
        with closing(sqlite3.connect(self.path)) as db, db:
            self.assertEqual(db.execute('SELECT count(*) FROM events').fetchone()[0], 2)

    def test_event_failure_rolls_back_budget(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("CREATE TRIGGER fail BEFORE INSERT ON events BEGIN SELECT RAISE(ABORT,'fault'); END")
        with self.assertRaises(sqlite3.DatabaseError): reserve(self.path, 'a', 50, 500)
        self.assertEqual(status(self.path)['reserved_risk_cents'], 0)

    def test_missing_corrupt_or_existing_book_never_resets(self):
        with self.assertRaises(FileExistsError): initialize(self.path, 'another')
        missing = self.path.parent / 'missing.db'
        with self.assertRaises(sqlite3.Error): status(missing)
        self.assertFalse(missing.exists())
        with closing(sqlite3.connect(self.path)) as db, db: db.execute('PRAGMA user_version=99')
        with self.assertRaises(ValueError): reserve(self.path, 'a', 50, 500)

    def test_invalid_amounts_and_unknown_cancel_fail_closed(self):
        for value in (True, .5, '50', 0, -1, 51):
            with self.assertRaises(ValueError): reserve(self.path, 'a', value, 500)
        with self.assertRaises(ValueError): cancel(self.path, 'missing')
        self.assertFalse(status(self.path)['execution_eligible'])
        self.assertFalse(status(self.path)['live_orders_enabled'])
