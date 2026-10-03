"""Deterministic diagnostic for current BTC data; never approves a strategy/order."""
import hashlib
import json
import time
from pathlib import Path

from btc_capture import INSTRUMENT, capture_status
from btc_supervisor import instrument, write_json
from operacion import InstanceLock

METADATA_MAX_AGE_MS = 86_400_000  # Local research policy, not a broker guarantee.


def assess(directory, now=None):
    now = int(time.time() * 1000) if now is None else now
    if type(now) is not int or now < 0:
        raise ValueError('Invalid diagnostic time')
    directory = Path(directory)
    feed = capture_status(directory / 'observations.db', now)
    checks = []

    def check(code, ok, detail):
        checks.append({'code': code, 'status': 'PASS' if ok else 'BLOCKED', 'detail': detail})

    check('CURRENT_DATA', feed['status'] == 'FRESH', feed['status'])
    metadata_hash = None
    try:
        file = directory / 'instrument.json'
        with file.open('rb') as stream:
            raw = stream.read(1_000_001)
        if len(raw) > 1_000_000:
            raise ValueError('Metadata too large')
        metadata_hash = hashlib.sha256(raw).hexdigest()
        value = json.loads(raw)
        if not isinstance(value, dict) or value.get('instrument') != INSTRUMENT:
            raise ValueError('Wrong instrument')
        if (value.get('symbol'), value.get('base'), value.get('quote'),
                value.get('timezone'), value.get('bar_interval_ms')) != ('BTCUSDT', 'BTC', 'USDT', 'UTC', 60000):
            raise ValueError('Wrong instrument units')
        filters = value.get('filters')
        if not isinstance(filters, dict) or any(not isinstance(v, dict) or v.get('filterType') != k for k, v in filters.items()):
            raise ValueError('Invalid stored filters')
        # Structural validation only. Synthetic flags here do not assert current tradability.
        instrument({'symbols': [{'symbol': 'BTCUSDT', 'baseAsset': 'BTC', 'quoteAsset': 'USDT',
                    'status': 'TRADING', 'isSpotTradingAllowed': True, 'filters': list(filters.values())}]}, value.get('received_at'))
        check('INSTRUMENT_METADATA', True, 'Estructura válida; no confirma condiciones de cuenta')
        age = now - value['received_at']
        check('METADATA_FRESHNESS', 0 <= age <= METADATA_MAX_AGE_MS,
              'Vigente según política local de 24 h' if 0 <= age <= METADATA_MAX_AGE_MS else 'Ficha caducada o fecha futura')
    except (OSError, ValueError, TypeError, KeyError):
        check('INSTRUMENT_METADATA', False, 'Ficha ausente, ilegible o inválida')
        check('METADATA_FRESHNESS', False, 'No se puede verificar')

    data_ready = all(c['status'] == 'PASS' for c in checks)
    # No file field or fresh quote can bypass these not-yet-implemented acceptance gates.
    for code, detail in (
        ('COST_MODEL', 'Falta modelo versionado de comisiones, spread y deslizamiento'),
        ('EUR_QUOTE_CONVERSION', 'Presupuesto EUR y cotización USDT: conversión verificable pendiente'),
        ('OPERATING_RULES', 'Falta validar mínimos, redondeo y reglas aplicables al simulador'),
        ('STRATEGY_APPROVAL', 'Falta conectar expediente de estrategia y revisión previa'),
        ('PAPER_RISK_GATE', 'Falta conectar límites persistentes y veto con PAPER actual'),
    ):
        check(code, False, detail)
    return {'schema_version': 1, 'policy_version': 'btc-readiness-1', 'observed_at': now,
            'instrument': INSTRUMENT, 'mode': 'DIAGNOSTIC_ONLY', 'data_ready': data_ready,
            'paper_ready': False, 'execution_eligible': False, 'live_orders_enabled': False,
            'metadata_sha256': metadata_hash, 'checks': checks,
            'blockers': [c['code'] for c in checks if c['status'] != 'PASS']}


def persist(report, output):
    """Serialize writers; stable fingerprint avoids repeat notifications for the same blockers."""
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    stable = {k: v for k, v in report.items() if k != 'observed_at'}
    fingerprint = hashlib.sha256(json.dumps(stable, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    with InstanceLock(output.parent):
        try:
            previous = json.loads(output.read_text(encoding='utf-8'))
            previous_fingerprint = previous.get('fingerprint') if isinstance(previous, dict) else None
        except (OSError, ValueError):
            previous_fingerprint = None
        changed = previous_fingerprint != fingerprint
        write_json(output, {**report, 'fingerprint': fingerprint})
    return {'changed': changed, 'paper_ready': report['paper_ready'], 'blockers': report['blockers'],
            'report': str(output)}


def main():
    import argparse
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-dir', type=Path, default=root / 'data/current_btc')
    parser.add_argument('--output', type=Path, default=root / 'data/diagnostics/paper_readiness.json')
    args = parser.parse_args()
    print(json.dumps(persist(assess(args.data_dir), args.output), ensure_ascii=False))


if __name__ == '__main__':
    main()
