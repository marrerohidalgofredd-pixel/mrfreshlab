"""Immutable intake revisions in the campaign ledger; never creates runnable trials."""
import hashlib
import json
from pathlib import Path
from campaigns import Campaigns, encode, now, text
from incubator import intake
from temporal_validation import digest


class IncubatorRegistry:
    def __init__(self, ledger):
        if not isinstance(ledger, Campaigns):
            raise TypeError('Campaigns ledger required')
        self.ledger = ledger
        with ledger.connection() as db:
            db.executescript('''
            CREATE TABLE IF NOT EXISTS incubator_revisions(
              seq INTEGER PRIMARY KEY AUTOINCREMENT,
              study TEXT NOT NULL, revision INTEGER NOT NULL,
              request_id TEXT NOT NULL UNIQUE, request_hash TEXT NOT NULL,
              created TEXT NOT NULL, payload TEXT NOT NULL, payload_hash TEXT NOT NULL,
              UNIQUE(study, revision));
            ''')

    @staticmethod
    def _decode(row):
        payload = json.loads(row['payload'])
        if digest(payload) != row['payload_hash']:
            raise ValueError('Incubator revision altered')
        return dict(study=row['study'], revision=row['revision'], created=row['created'],
                    payload_sha256=row['payload_hash'], **payload)

    def register(self, study, market, evidence, artifacts, request_id, *, expected_revision=0):
        """Artifacts are checked before commit. Flags in evidence remain declarations.

        A retry returns its original revision only for the identical request. An
        update appends a revision; optimistic locking prevents a lost update.
        """
        study = text(study, 'Estudio')
        request_id = text(request_id, 'Solicitud')
        if type(expected_revision) is not int or expected_revision < 0:
            raise ValueError('Revisión esperada inválida')
        if not isinstance(evidence, dict) or not isinstance(artifacts, list) or not artifacts:
            raise ValueError('Evidencia y archivos requeridos')
        # Round-trip: reject NaN and detach caller-owned mutable structures.
        evidence = json.loads(encode(evidence))
        files = []
        for item in artifacts:
            if not isinstance(item, dict) or set(item) != {'path', 'sha256'}:
                raise ValueError('Ficha de archivo inválida')
            path = Path(item['path']).resolve(strict=True)
            if not path.is_file():
                raise ValueError('Archivo requerido')
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            if actual != item['sha256']:
                raise ValueError('Archivo cambiado o hash incorrecto')
            files.append({'path': str(path), 'sha256': actual})
        if len({f['path'] for f in files}) != len(files):
            raise ValueError('Archivo duplicado')
        files.sort(key=lambda f: f['path'])
        request = dict(study=study, market=market, evidence=evidence, artifacts=files,
                       expected_revision=expected_revision)
        signature = digest(request)
        with self.ledger.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            old = db.execute('SELECT * FROM incubator_revisions WHERE request_id=?', (request_id,)).fetchone()
            if old:
                if old['request_hash'] != signature:
                    raise ValueError('Solicitud repetida con contenido distinto')
                return self._decode(old)
            previous = db.execute('SELECT * FROM incubator_revisions WHERE study=? ORDER BY revision DESC LIMIT 1', (study,)).fetchone()
            current = previous['revision'] if previous else 0
            if current != expected_revision:
                raise ValueError('El estudio cambió; revisar antes de actualizar')
            if previous:
                prior = self._decode(previous)
                if prior['market'] != market:
                    raise ValueError('No se puede cambiar el mercado de un estudio')
            result = intake(market, evidence)
            payload = dict(market=market, evidence=evidence, artifacts=files, assessment=result,
                           previous_sha256=previous['payload_hash'] if previous else None,
                           runnable=False, campaign_id=None,
                           next_action='RESOLVE_DATA_OR_MODEL' if result['blockers'] else 'REVIEW_DECLARED_EVIDENCE',
                           note='Hashes checked at registration; declarations are not independent verification. No trial or order created.')
            db.execute('INSERT INTO incubator_revisions(study,revision,request_id,request_hash,created,payload,payload_hash) VALUES(?,?,?,?,?,?,?)',
                       (study, current + 1, request_id, signature, now(), encode(payload), digest(payload)))
            return self._decode(db.execute('SELECT * FROM incubator_revisions WHERE request_id=?', (request_id,)).fetchone())

    def history(self, study):
        with self.ledger.connection() as db:
            records = [self._decode(row) for row in db.execute('SELECT * FROM incubator_revisions WHERE study=? ORDER BY revision', (study,))]
        previous = None
        for index, record in enumerate(records, 1):
            if record['revision'] != index or record['previous_sha256'] != previous:
                raise ValueError('Incubator history chain broken')
            previous = record['payload_sha256']
        return records

    def status(self):
        with self.ledger.connection() as db:
            studies = [r[0] for r in db.execute('SELECT DISTINCT study FROM incubator_revisions ORDER BY study')]
        return {'studies': [self.history(s)[-1] for s in studies],
                'scope': 'RESEARCH_INTAKE_ONLY', 'live_orders_enabled': False,
                'execution_eligible': False}
