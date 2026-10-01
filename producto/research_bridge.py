"""Read local research inputs using the recovered v0.9 calculation engine.

No network calls, directional votes, invented confidence, or auto-approved facts.
"""
from __future__ import annotations
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

CORE = Path(__file__).resolve().parent / 'core_v09'
sys.path.insert(0, str(CORE))
from coordinador import process
from oficina_departamentos import ROLES, FOLLOWUPS
from analista_acciones import metric
from motor_departamentos import seasonality

ROLE_MAP = dict(zip(
    ('screener', 'dcf', 'risk', 'earnings', 'portfolio', 'technical', 'dividends', 'competitive', 'patterns', 'macro'),
    ('seleccion', 'dcf', 'riesgo', 'resultados', 'cartera', 'tecnico', 'dividendos', 'competencia', 'patrones', 'macro')))

class LocalResearch:
    def __init__(self, inbox, data_dir):
        self.inbox = Path(inbox)
        self.data_dir = Path(data_dir)
        self.inbox.mkdir(parents=True, exist_ok=True)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.cache = {}
        self.latest = {}
        self.audit_path = self.data_dir / 'research_events.jsonl'
        self.events = []
        if self.audit_path.exists():
            for line in self.audit_path.read_text(encoding='utf-8').splitlines():
                event = json.loads(line)
                self.latest[event['department']] = event['signature']
                self.events.append(event)
            self.events = self.events[-100:]

    def build_reports(self, today=None):
        today = today or datetime.now(timezone.utc).date()
        analyses, reports = {}, {}
        for role, key in ROLE_MAP.items():
            names = [role + '.csv', role + '.meta.json'] if role in ('technical', 'patterns') else [role + '.json']
            raw = []
            try:
                raw = [(self.inbox / n).read_bytes() for n in names]
                signature = hashlib.sha256(json.dumps([b.hex() for b in raw] + [str(today)]).encode()).hexdigest()
                if self.cache.get(key, {}).get('signature') == signature:
                    analysis = self.cache[key]
                else:
                    payload, meta, _ = process(role, self.inbox, today)
                    if raw != [(self.inbox / n).read_bytes() for n in names]:
                        raise ValueError('Los archivos cambiaron durante la lectura; se reintentará en el siguiente ciclo.')
                    if role == 'technical':
                        output = metric(payload, today=today)
                    elif role == 'patterns':
                        output = seasonality(payload)
                    else:
                        output = ROLES[role][4](payload)
                    json.dumps(output, allow_nan=False)
                    analysis = {'status': 'ready', 'source': meta['fuente'], 'date': meta['fecha_datos'],
                                'age_days': (today - datetime.fromisoformat(meta['fecha_datos']).date()).days,
                                'metadata': meta, 'output': output, 'signature': signature,
                                'detail': 'Análisis parcial calculado; sin voto direccional ni confianza calibrada.',
                                'followups': FOLLOWUPS[role], 'files': names}
            except (OSError, ValueError, TypeError, KeyError, AttributeError, ArithmeticError) as exc:
                missing = any(not (self.inbox / n).is_file() for n in names)
                detail = ('Faltan: ' + ', '.join(n for n in names if not (self.inbox / n).is_file())) if missing else str(exc)
                signature = hashlib.sha256(json.dumps([b.hex() for b in raw] + [str(today), detail]).encode()).hexdigest()
                analysis = {'status': 'missing' if missing else 'invalid', 'detail': detail,
                            'signature': signature, 'files': names, 'followups': ROLES[role][3], 'output': None}
            self.cache[key] = analysis
            if analysis['status'] == 'ready':
                history = self.data_dir / 'results' / key
                history.mkdir(parents=True, exist_ok=True)
                result_path = history / (signature + '.json')
                if not result_path.exists():
                    temporary = result_path.with_suffix('.tmp')
                    temporary.write_text(json.dumps(analysis, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
                    temporary.replace(result_path)
            analyses[key] = analysis
            reports[key] = {'status': 'ok' if analysis['status'] == 'ready' else ('pending' if analysis['status'] == 'missing' else 'error'),
                            'reason': analysis['detail'], 'research_hash': analysis['signature'],
                            'missing_data': [{'key': 'integration.validated_signal_policy',
                                              'description': 'Falta una política validada para convertir análisis parciales en votos y confianza.',
                                              'context': {'pipeline': 'local_research_v013'}}]}
            if self.latest.get(key) != signature:
                event = {'event_id': (self.events[-1]['event_id'] + 1) if self.events else 1, 'created_at': datetime.now(timezone.utc).isoformat(),
                         'department': key, 'status': analysis['status'], 'signature': signature,
                         'message': analysis['detail'], 'source': analysis.get('source'), 'date': analysis.get('date')}
                with self.audit_path.open('a', encoding='utf-8') as stream:
                    stream.write(json.dumps(event, ensure_ascii=False) + '\n')
                self.latest[key] = signature
                self.events.append(event)
        return reports, {'analyses': analyses, 'events': list(reversed(self.events[-100:])),
                         'ready_count': sum(a['status'] == 'ready' for a in analyses.values()),
                         'signal_policy': 'NOT_CONFIGURED', 'input_directory': str(self.inbox.resolve())}
