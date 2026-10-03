"""Service adapter for explicit synthetic stop scenarios, never current-market execution."""
from pathlib import Path
from decimal import Decimal, ROUND_CEILING
import time
import paper_reservations as book


class PaperRiskService:
    def __init__(self, data_root):
        self.path = Path(data_root) / 'paper_risk_scenarios.db'

    def snapshot(self):
        if not self.path.exists():
            return {'state': 'NOT_INITIALIZED', 'mode': 'PAPER_RESERVATION_TEST_ONLY',
                    'execution_eligible': False, 'live_orders_enabled': False}
        snapshot = book.status(self.path)
        return {**snapshot, 'state': 'HALTED' if snapshot['halted'] else 'READY_FOR_SCENARIOS'}

    def initialize(self):
        try:
            book.initialize(self.path, 'local-synthetic-eur50-v1')
        except FileExistsError:
            pass  # Existing/corrupt books are read, never reset.
        return self.snapshot()

    def run(self, request_id, scenario):
        reserved = book.size_and_reserve(self.path, request_id, scenario, int(time.time()*1000))
        if reserved['state'] not in ('RESERVED', 'SETTLED'):
            return reserved
        # Only the adverse modeled stop is simulated. Caller cannot submit P&L or fills.
        loss = int((Decimal(reserved['sizing']['modeled_loss_eur'])*100).to_integral_value(rounding=ROUND_CEILING))
        settled = book.settle_simulation(self.path, request_id, -loss)
        return {**settled, 'request_id': request_id, 'simulation': 'SYNTHETIC_MODELED_STOP',
                'net_pnl_cents': -loss, 'sizing': reserved['sizing'],
                'note': 'Ensayo de controles con supuestos aportados; no cotización, fill ni estrategia validada.'}
