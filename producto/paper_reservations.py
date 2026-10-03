"""Isolated technical PAPER reservations. Never authorizes execution.

Amounts are integer euro cents. Only synthetic realized P&L, no account import.
Each file is an explicitly initialized test book, not a trading account.
"""
import sqlite3
import json
from copy import deepcopy
from decimal import Decimal, ROUND_CEILING
from paper_sizing import size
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
        if db.execute('PRAGMA user_version').fetchone()[0] != 2:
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
            CREATE TABLE book(id INTEGER PRIMARY KEY CHECK(id=1), name TEXT NOT NULL,
                equity INTEGER NOT NULL, halted INTEGER NOT NULL CHECK(halted IN (0,1)));
            CREATE TABLE reservations(
                request_id TEXT PRIMARY KEY, risk INTEGER NOT NULL CHECK(risk>0),
                cash INTEGER NOT NULL CHECK(cash>0),
                state TEXT NOT NULL CHECK(state IN ('RESERVED','CANCELLED','SETTLED')));
            CREATE TABLE settlements(request_id TEXT PRIMARY KEY, pnl INTEGER NOT NULL);
            CREATE TABLE scenarios(request_id TEXT PRIMARY KEY, input TEXT NOT NULL, result TEXT NOT NULL);
            CREATE TABLE events(seq INTEGER PRIMARY KEY, request_id TEXT NOT NULL,
                action TEXT NOT NULL, recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
            PRAGMA user_version=2;
        ''')
        db.execute('INSERT INTO book VALUES(1,?,5000,0)', (book_id,))
        db.commit()
    finally:
        db.close()


def _snapshot(db):
    name, equity, halted = db.execute('SELECT name,equity,halted FROM book WHERE id=1').fetchone()
    risk, cash = db.execute("SELECT COALESCE(SUM(risk),0),COALESCE(SUM(cash),0) "
                            "FROM reservations WHERE state='RESERVED'").fetchone()
    if not 0 <= risk <= 500 or not 0 <= cash <= 5000:
        raise ValueError('Libro incoherente: límites excedidos')
    return {'book_id': name, 'realized_equity_cents': equity, 'halted': bool(halted),
            'mode': 'PAPER_RESERVATION_TEST_ONLY', 'reserved_risk_cents': risk,
            'reserved_cash_cents': cash,
            'available_risk_cents': 0 if halted else max(0, 500-max(0,5000-equity)-risk),
            'per_trade_cap_cents': max(0,min(5000,equity)//100),
            'available_cash_cents': max(0,min(5000,equity)-cash), 'execution_eligible': False,
            'live_orders_enabled': False}


def status(path):
    with _transaction(path) as db:
        return _snapshot(db)


def reserve(path, request_id, risk_cents, cash_cents):
    """Atomically reserve both budgets, idempotently by request ID and amounts."""
    with _transaction(path) as db:
        return _reserve(db, request_id, risk_cents, cash_cents)


def _reserve(db, request_id, risk_cents, cash_cents):
    _key(request_id)
    risk, cash = _amount(risk_cents), _amount(cash_cents)
    if not 0 < risk <= 50 or not risk <= cash:
        raise ValueError('Riesgo: 1–50 céntimos, no superior al efectivo')
    current = _snapshot(db)
    previous = db.execute('SELECT risk,cash,state FROM reservations WHERE request_id=?',
                          (request_id,)).fetchone()
    if previous:
        if previous[:2] != (risk, cash):
            raise ValueError('Identificador reutilizado con otros importes')
        return {**current, 'request_id': request_id, 'state': previous[2], 'changed': False}
    if (current['halted'] or risk > current['per_trade_cap_cents'] or
            risk > current['available_risk_cents'] or cash > current['available_cash_cents']):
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
        if row[0] == 'SETTLED':
            raise ValueError('No se cancela una simulación liquidada')
        changed = row[0] == 'RESERVED'
        if changed:
            db.execute("UPDATE reservations SET state='CANCELLED' WHERE request_id=?", (request_id,))
            db.execute("INSERT INTO events(request_id,action) VALUES(?,'CANCEL')", (request_id,))
        return {**_snapshot(db), 'request_id': request_id, 'state': 'CANCELLED', 'changed': changed}


def settle_simulation(path, request_id, net_pnl_cents):
    """Record completed synthetic result net of all costs, once; never broker fills."""
    _key(request_id)
    if type(net_pnl_cents) is not int or abs(net_pnl_cents) > 100000000:
        raise ValueError('Resultado neto inválido: céntimos enteros requeridos')
    with _transaction(path) as db:
        previous = db.execute('SELECT pnl FROM settlements WHERE request_id=?', (request_id,)).fetchone()
        if previous:
            if previous[0] != net_pnl_cents:
                raise ValueError('Resultado duplicado contradictorio')
            return {**_snapshot(db), 'state': 'SETTLED', 'changed': False}
        row = db.execute('SELECT state,risk FROM reservations WHERE request_id=?', (request_id,)).fetchone()
        if row is None or row[0] != 'RESERVED':
            raise ValueError('Requiere reserva vigente de simulación')
        equity = _snapshot(db)['realized_equity_cents'] + net_pnl_cents
        # Preserve losses exceeding the forecast; halt rather than reject the loss.
        db.execute('UPDATE book SET equity=?, halted=MAX(halted,?) WHERE id=1',
                   (equity, int(equity <= 4500 or -net_pnl_cents > row[1])))
        db.execute('INSERT INTO settlements VALUES(?,?)', (request_id,net_pnl_cents))
        db.execute("UPDATE reservations SET state='SETTLED' WHERE request_id=?", (request_id,))
        db.execute("INSERT INTO events(request_id,action) VALUES(?,'SETTLE_SIMULATION')", (request_id,))
        return {**_snapshot(db), 'state': 'SETTLED', 'changed': True}


def size_and_reserve(path, request_id, scenario, now):
    """Size against persisted budget and reserve in ONE transaction, for testing only."""
    _key(request_id)
    encoded = json.dumps(scenario, sort_keys=True, allow_nan=False)
    with _transaction(path) as db:
        current = _snapshot(db)
        previous = db.execute('SELECT input,result FROM scenarios WHERE request_id=?', (request_id,)).fetchone()
        if previous:
            if previous[0] != encoded:
                raise ValueError('Escenario duplicado contradictorio')
            state = db.execute('SELECT state FROM reservations WHERE request_id=?', (request_id,)).fetchone()[0]
            return {**current, 'state': state, 'changed': False, 'sizing': json.loads(previous[1])}
        if db.execute('SELECT 1 FROM reservations WHERE request_id=?', (request_id,)).fetchone():
            raise ValueError('ID ya pertenece a otra reserva')
        if current['halted']:
            return {**current, 'state': 'BLOCKED', 'changed': False}
        data = deepcopy(scenario)
        # Caller cannot replace persisted equity, cash or reservations.
        data['account'] = {'cash_eur': str(Decimal(current['available_cash_cents'])/100),
            'reserved_loss_eur': str(Decimal(current['reserved_risk_cents'])/100),
            'risk_request_eur': scenario['account']['risk_request_eur'],
            'equity_history_eur': ['50',str(Decimal(current['realized_equity_cents'])/100)]}
        result = size(data, now)
        if result['decision'] != 'FITS_EXPLICIT_SCENARIO':
            return {**current, 'state': 'BLOCKED', 'changed': False, 'sizing': result}
        # Round the amounts consumed UP, never under-reserve fractional cents.
        risk, cash = (int((Decimal(result[k])*100).to_integral_value(rounding=ROUND_CEILING))
                      for k in ('modeled_loss_eur','cash_debit_eur'))
        reserved = _reserve(db, request_id, risk, cash)
        if reserved['state'] == 'RESERVED':
            db.execute('INSERT INTO scenarios VALUES(?,?,?)',
                       (request_id,encoded,json.dumps(result,sort_keys=True)))
        return {**reserved, 'sizing': result}
