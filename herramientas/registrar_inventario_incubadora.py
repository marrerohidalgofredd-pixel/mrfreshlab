"""Offline, explicit bootstrap of the four local research inventories; no downloads."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'producto'))
from campaigns import Campaigns
from incubator import MARKETS
from incubator_registry import IncubatorRegistry
from temporal_validation import digest


def artifact(path):
    return {'path': str(path.resolve()), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def inventory():
    history = REPO / 'producto/data/history/BTCUSDT_1h_2021-09_2026-08'
    manifest = history / 'manifest.json'
    m = json.loads(manifest.read_text(encoding='utf-8-sig'))
    data = artifact(history / 'candles.json')
    if data['sha256'] != m['normalized_sha256']:
        raise ValueError('BTC dataset differs from original audit')
    base = dict(calendar_verified=False, costs_verified=False, product_model_verified=False,
                integrity_verified=False, final_independent=False)
    items = [('btc', dict(base, instrument=MARKETS['btc'], start='2021-09-01T00:00:00Z',
                         end_exclusive='2026-09-01T00:00:00Z', dataset_sha256=data['sha256'],
                         observed_rows=m['candles'], missing_hours=m['integrity']['missing_bars'],
                         note='60 months acquired; unresolved gaps and reused final. No verified cost/model.'),
              [artifact(manifest), data])]
    for market, symbol in [('gold', 'XAU'), ('nasdaq', 'USATECH'), ('sp500', 'USA500')]:
        if market == 'gold':
            paths = sorted(p for n in (3, 4, 5) for p in (REPO / f'estudios/oro-piloto-{n}/raw').glob('*.csv'))
            end, expected = '2022-12-01T00:00:00Z', 6
        else:
            paths = sorted((REPO / 'estudios/indices-piloto-1/raw').glob(f'{symbol}*.csv'))
            end, expected = '2022-10-01T00:00:00Z', 2
        if len(paths) != expected:
            raise ValueError(f'{market}: missing or ambiguous source files')
        files = [artifact(p) for p in paths]
        # Hash a portable bundle descriptor, not an invented normalized candle file.
        bundle = [{'file': p.name, 'sha256': f['sha256']} for p, f in zip(paths, files)]
        items.append((market, dict(base, instrument=MARKETS[market], start='2022-09-01T00:00:00Z',
                                  end_exclusive=end, dataset_sha256=digest(bundle),
                                  hash_kind='source_bundle_descriptor',
                                  note='Inspected research sample; calendar, costs and executable model not verified.'), files))
    return items


def register(database):
    # Prepare and check every source before writing the first inventory entry.
    items = inventory()
    registry = IncubatorRegistry(Campaigns(database))
    for market, evidence, files in items:
        registry.register(f'inventory-{market}', market, evidence, files,
                          f'inventory-20261004-{market}', expected_revision=0)
    return registry.status()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--database', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = register(args.database)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'studies': len(result['studies']), 'scope': result['scope'],
                      'live_orders_enabled': False}))
