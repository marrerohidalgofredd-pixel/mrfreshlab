"""Isolated technical PAPER reservations. Never authorizes execution.

Amounts are integer euro cents. No fills, P&L, account import or valuation API.
Each file is an explicitly initialized test book, not a trading account.
"""
import sqlite3
from contextlib import contextmanager
from pathlib import Path


def _amount(value):
    if type(value) is not int or not 0 <= value <= 5000:
        raise ValueError('Importe requerido: céntimos enteros entre 0 y 5000')
    return value


def _key(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 128:
        raise ValueError('Identificador requerido (1–128 caracteres)')
    return value


@contextmanager
def _transaction(path):
    # mode=rw must not silently create a fresh budget when a book goes missing.
    db = sqlite3.connect(Path(path).resolve().as_uri() + '?mode=rw', uri=True, timeout=5)
    try:
        db.execute('BEGIN IMMEDIATE')
        if db.execute('PRAGMA user_version').fetchone()[0] != 1:
            raise ValueError('Versión de libro incompatible')
        if db.execute('SELECT count(*) FROM book WHERE id=1').fetchone()[0] != 1:
            raise ValueError('Libro sin identidad')
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


def initialize(path, book_id):
    """Explicit new isolated test book. Existing files are never overwritten."""
    _key(book_id)
    path = Path(path)
    with path.open('xb'):
        pass
    db = sqlite3.connect(path)
    try:
        db.executescript('''
            BEGIN IMMEDIATE;
            CREATE TABLE book(id INTEGER PRIMARY KEY CHECK(id=1), name TEXT NOT NULL);
            CREATE TABLE reservations(
                request_id TEXT PRIMARY KEY, risk INTEGER NOT NULL CHECK(risk>0),
                cash INTEGER NOT NULL CHECK(cash>0),
                state TEXT NOT NULL CHECK(state IN ('RESERVED','CANCELLED')));
            CREATE TABLE events(seq INTEGER PRIMARY KEY, request_id TEXT NOT NULL,
                action TEXT NOT NULL, recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
            PRAGMA user_version=1;
        ''')
        db.execute('INSERT INTO book VALUES(1,?)', (book_id,))
        db.commit()
    finally:
        db.close()


def _snapshot(db):
    risk, cash = db.execute("SELECT COALESCE(SUM(risk),0),COALESCE(SUM(cash),0) "
                            "FROM reservations WHERE state='RESERVED'").fetchone()
    if not 0 <= risk <= 500 or not 0 <= cash <= 5000:
        raise ValueError('Libro incoherente: límites excedidos')
    return {'book_id': db.execute('SELECT name FROM book WHERE id=1').fetchone()[0],
            'mode': 'PAPER_RESERVATION_TEST_ONLY', 'reserved_risk_cents': risk,
            'reserved_cash_cents': cash, 'available_risk_cents': 500-risk,
            'available_cash_cents': 5000-cash, 'execution_eligible': False,
            'live_orders_enabled': False}


def status(path):
    with _transaction(path) as db:
        return _snapshot(db)


def reserve(path, request_id, risk_cents, cash_cents):
    """Atomically reserve both budgets, idempotently by request ID and amounts."""
    _key(request_id)
    risk, cash = _amount(risk_cents), _amount(cash_cents)
    if not 0 < risk <= 50 or not risk <= cash:
        raise ValueError('Riesgo: 1–50 céntimos, no superior al efectivo')
    with _transaction(path) as db:
        current = _snapshot(db)
        previous = db.execute('SELECT risk,cash,state FROM reservations WHERE request_id=?',
                              (request_id,)).fetchone()
        if previous:
            if previous[:2] != (risk, cash):
                raise ValueError('Identificador reutilizado con otros importes')
            return {**current, 'request_id': request_id, 'state': previous[2], 'changed': False}
        if risk > current['available_risk_cents'] or cash > current['available_cash_cents']:
            return {**current, 'request_id': request_id, 'state': 'BLOCKED', 'changed': False}
        db.execute("INSERT INTO reservations VALUES(?,?,?,'RESERVED')", (request_id,risk,cash))
        db.execute("INSERT INTO events(request_id,action) VALUES(?,'RESERVE')", (request_id,))
        return {**_snapshot(db), 'request_id': request_id, 'state': 'RESERVED', 'changed': True}


def cancel(path, request_id):
    """Cancel a pre-execution reservation only; never represents closing a trade."""
    _key(request_id)
    with _transaction(path) as db:
        _snapshot(db)
        row = db.execute('SELECT state FROM reservations WHERE request_id=?', (request_id,)).fetchone()
        if row is None:
            raise ValueError('Reserva desconocida')
        changed = row[0] == 'RESERVED'
        if changed:
            db.execute("UPDATE reservations SET state='CANCELLED' WHERE request_id=?", (request_id,))
            db.execute("INSERT INTO events(request_id,action) VALUES(?,'CANCEL')", (request_id,))
        return {**_snapshot(db), 'request_id': request_id, 'state': 'CANCELLED', 'changed': changed}
