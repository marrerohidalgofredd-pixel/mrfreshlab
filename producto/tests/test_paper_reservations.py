import sqlite3
from contextlib import closing
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from paper_reservations import initialize, reserve, cancel, status, settle_simulation, size_and_reserve
from test_paper_sizing import scenario


class ReservationTests(unittest.TestCase):
    def test_realized_losses_reduce_budget_and_cap(self):
        reserve(self.path, 'a', 50, 500)
        settle_simulation(self.path, 'a', -50)
        r = status(self.path)
        self.assertEqual(r['realized_equity_cents'], 4950)
        self.assertEqual(r['available_risk_cents'], 450)
        self.assertEqual(r['per_trade_cap_cents'], 49)
        self.assertEqual(reserve(self.path, 'b', 50, 500)['state'], 'BLOCKED')

    def test_loss_floor_survives_reopen_and_profit(self):
        # Existing reservations remain settleable after a loss exceeds its forecast.
        reserve(self.path, 'loss', 50, 500)
        reserve(self.path, 'profit', 50, 500)
        settle_simulation(self.path, 'loss', -500)
        self.assertTrue(status(self.path)['halted'])
        settle_simulation(self.path, 'profit', 1000)
        self.assertEqual(status(self.path)['realized_equity_cents'], 5500)
        self.assertTrue(status(self.path)['halted'])
        self.assertEqual(reserve(self.path, 'next', 1, 1)['state'], 'BLOCKED')

    def test_settlement_once_conflict_and_cancel(self):
        reserve(self.path, 'a', 50, 500)
        settle_simulation(self.path, 'a', -20)
        self.assertFalse(settle_simulation(self.path, 'a', -20)['changed'])
        with self.assertRaises(ValueError): settle_simulation(self.path, 'a', -21)
        with self.assertRaises(ValueError): cancel(self.path, 'a')
        self.assertEqual(status(self.path)['realized_equity_cents'], 4980)

    def test_settlement_audit_failure_rolls_back_equity_and_state(self):
        reserve(self.path, 'a', 50, 500)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("CREATE TRIGGER fail_settle BEFORE INSERT ON events WHEN NEW.action='SETTLE_SIMULATION' BEGIN SELECT RAISE(ABORT,'fault'); END")
        with self.assertRaises(sqlite3.Error): settle_simulation(self.path, 'a', -500)
        self.assertEqual(status(self.path)['realized_equity_cents'], 5000)
        self.assertEqual(status(self.path)['reserved_risk_cents'], 50)
        self.assertFalse(status(self.path)['halted'])

    def test_sizing_uses_book_not_caller_balance_and_retries_do_not_resize(self):
        s = scenario()
        s['account']['cash_eur'] = '999999'
        s['account']['equity_history_eur'] = ['999999']
        r = size_and_reserve(self.path, 'sized', s, 100001)
        self.assertEqual(r['state'], 'RESERVED')
        self.assertLessEqual(r['reserved_cash_cents'], 5000)
        self.assertFalse(size_and_reserve(self.path, 'sized', s, 99999999)['changed'])
        self.assertEqual(status(self.path)['reserved_cash_cents'], r['reserved_cash_cents'])
        s['costs']['entry_fee'] = '.1'
        with self.assertRaises(ValueError): size_and_reserve(self.path, 'sized', s, 100001)

    def test_sizing_concurrent_and_stale_input(self):
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda i: size_and_reserve(self.path, 's'+str(i), scenario(), 100001), range(12)))
        self.assertTrue(any(r['state'] == 'RESERVED' for r in results))
        r = status(self.path)
        self.assertLessEqual(r['reserved_cash_cents'], 5000)
        self.assertLessEqual(r['reserved_risk_cents'], 500)
        self.assertEqual(size_and_reserve(self.path, 'stale', scenario(), 99999999)['state'], 'BLOCKED')
        self.assertEqual(status(self.path), r)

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
