"""Verify archived BTC inputs before a five-year gap diagnostic. No final access."""
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile
from campaign_gap import POLICY_60
from history_import import audit, parse_archive
from temporal_validation import candidates


def verify(folder):
    folder = Path(folder)
    raw = (folder / 'manifest.json').read_bytes()
    manifest = json.loads(raw)
    source = folder / 'candles.json'
    normalized = source.read_bytes()
    if hashlib.sha256(normalized).hexdigest() != manifest['normalized_sha256']:
        raise ValueError('Normalized data changed')
    rebuilt, partial, months = [], [], []
    for entry in manifest['archives']:
        month = entry['month']
        if month in months:
            raise ValueError('Duplicate archive month')
        months.append(month)
        name = f'BTCUSDT-1h-{month}'
        directory = Path(entry['archive_directory'])
        archive = (directory / (name + '.zip')).read_bytes()
        expected = (directory / (name + '.zip.CHECKSUM')).read_text().split()[0]
        if hashlib.sha256(archive).hexdigest() != expected or expected != entry['sha256']:
            raise ValueError('Archive checksum mismatch')
        rebuilt.extend(parse_archive(archive, month))
        scale = 1000 if month >= '2025-01' else 1
        with zipfile.ZipFile(io.BytesIO(archive)) as z:
            for row in csv.reader(io.StringIO(z.read(name + '.csv').decode('utf-8-sig'))):
                if int(row[6]) != int(row[0]) + 3600000 * scale - 1:
                    partial.append(int(row[0]) // scale)
    if rebuilt != json.loads(normalized):
        raise ValueError('Archives and normalized data differ')
    quality = audit(rebuilt)
    policy = {'id': POLICY_60, 'partial_times': partial,
              'source_manifest_sha256': hashlib.sha256(raw).hexdigest()}
    return source, policy, {'months': len(months), 'candles': len(rebuilt),
                            'quality': quality, 'partial_times': partial,
                            'source_sha256': hashlib.sha256(normalized).hexdigest(),
                            'live_orders_enabled': False, 'approval_eligible': False}


def create(store, folder, title):
    source, policy, report = verify(folder)
    cid = store.create(title, source, 'BTCUSDT / BINANCE SPOT / 1H',
                       'Original monthly archives reverified; five-year diagnostic, reused final; hypothetical costs.',
                       items=[c for c in candidates() if c['config']['stop_atr'] == 2],
                       final_usage='reused', gap_policy=policy)
    return cid, report
