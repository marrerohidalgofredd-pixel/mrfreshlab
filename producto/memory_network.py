from __future__ import annotations

import json
import sqlite3
import threading
import uuid
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping, Optional

AGENTS = (
    ("seleccion", "Selección"),
    ("dcf", "DCF / Valoración"),
    ("riesgo", "Riesgo"),
    ("resultados", "Resultados"),
    ("cartera", "Cartera"),
    ("tecnico", "Análisis Técnico"),
    ("dividendos", "Dividendos"),
    ("competencia", "Competencia"),
    ("patrones", "Patrones"),
    ("macro", "Macro"),
)

VALID_VOTES = {"ACCEPT", "REJECT", "ABSTAIN"}
OPEN_GAP_STATES = {"OPEN", "IN_REVIEW", "CONFLICT"}


def _utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def _j(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, default=str, separators=(",", ":"))


def _loads(value: Optional[str], default: Any = None) -> Any:
    if value is None:
        return default
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return default


def _id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


def _norm_key(value: Any) -> str:
    return str(value or "").strip().lower().replace(" ", "_")


def _clamp01(value: Any) -> float:
    try:
        f = float(value)
    except (TypeError, ValueError):
        return 0.0
    return max(0.0, min(1.0, f))


@dataclass(frozen=True)
class MemoryPolicy:
    meeting_quorum: int = 4
    accept_ratio: float = 0.75
    min_candidate_confidence: float = 0.55
    recent_limit: int = 12


class MemoryNetwork:
    """Persistent collective memory for the 10 Mrfresh agents.

    Principles:
    - Each agent keeps its own memory view.
    - Missing facts are registered as explicit gaps, never silently invented.
    - A discovered candidate opens a group review meeting.
    - Shared memory is updated only after quorum/acceptance rules pass.
    - Conflicting values never overwrite the current shared fact automatically.
    - Every important mutation is written to an audit event log.
    """

    def __init__(self, db_path: str | Path, *, policy: MemoryPolicy = MemoryPolicy()) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.policy = policy
        self._lock = threading.RLock()
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=15)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    @contextmanager
    def _db(self):
        conn = self._connect()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self) -> None:
        schema = """
        CREATE TABLE IF NOT EXISTS agents(
          agent_key TEXT PRIMARY KEY,
          label TEXT NOT NULL,
          created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS shared_memory(
          fact_key TEXT PRIMARY KEY,
          value_json TEXT NOT NULL,
          confidence REAL NOT NULL,
          source TEXT NOT NULL,
          evidence_json TEXT,
          verified_by_json TEXT NOT NULL,
          version INTEGER NOT NULL DEFAULT 1,
          updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS agent_memory(
          agent_key TEXT NOT NULL,
          fact_key TEXT NOT NULL,
          value_json TEXT NOT NULL,
          confidence REAL NOT NULL,
          source TEXT NOT NULL,
          scope TEXT NOT NULL,
          updated_at TEXT NOT NULL,
          PRIMARY KEY(agent_key, fact_key),
          FOREIGN KEY(agent_key) REFERENCES agents(agent_key)
        );

        CREATE TABLE IF NOT EXISTS gaps(
          gap_id TEXT PRIMARY KEY,
          fact_key TEXT NOT NULL,
          description TEXT NOT NULL,
          context_json TEXT,
          priority TEXT NOT NULL,
          status TEXT NOT NULL,
          created_by TEXT NOT NULL,
          discovered_by TEXT,
          created_at TEXT NOT NULL,
          resolved_at TEXT,
          last_meeting_id TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_gaps_fact_status ON gaps(fact_key, status);

        CREATE TABLE IF NOT EXISTS gap_watchers(
          gap_id TEXT NOT NULL,
          agent_key TEXT NOT NULL,
          noted_at TEXT NOT NULL,
          PRIMARY KEY(gap_id, agent_key),
          FOREIGN KEY(gap_id) REFERENCES gaps(gap_id),
          FOREIGN KEY(agent_key) REFERENCES agents(agent_key)
        );

        CREATE TABLE IF NOT EXISTS proposals(
          proposal_id TEXT PRIMARY KEY,
          gap_id TEXT NOT NULL,
          fact_key TEXT NOT NULL,
          value_json TEXT NOT NULL,
          source TEXT NOT NULL,
          evidence_json TEXT,
          confidence REAL NOT NULL,
          proposed_by TEXT NOT NULL,
          status TEXT NOT NULL,
          created_at TEXT NOT NULL,
          finalized_at TEXT,
          FOREIGN KEY(gap_id) REFERENCES gaps(gap_id)
        );
        CREATE INDEX IF NOT EXISTS idx_proposals_gap_status ON proposals(gap_id, status);

        CREATE TABLE IF NOT EXISTS meetings(
          meeting_id TEXT PRIMARY KEY,
          proposal_id TEXT NOT NULL,
          gap_id TEXT NOT NULL,
          status TEXT NOT NULL,
          quorum_required INTEGER NOT NULL,
          accept_ratio_required REAL NOT NULL,
          opened_at TEXT NOT NULL,
          closed_at TEXT,
          FOREIGN KEY(proposal_id) REFERENCES proposals(proposal_id),
          FOREIGN KEY(gap_id) REFERENCES gaps(gap_id)
        );

        CREATE TABLE IF NOT EXISTS reviews(
          meeting_id TEXT NOT NULL,
          agent_key TEXT NOT NULL,
          vote TEXT NOT NULL,
          confidence REAL NOT NULL,
          reason TEXT NOT NULL,
          created_at TEXT NOT NULL,
          PRIMARY KEY(meeting_id, agent_key),
          FOREIGN KEY(meeting_id) REFERENCES meetings(meeting_id),
          FOREIGN KEY(agent_key) REFERENCES agents(agent_key)
        );

        CREATE TABLE IF NOT EXISTS events(
          event_id INTEGER PRIMARY KEY AUTOINCREMENT,
          event_type TEXT NOT NULL,
          agent_key TEXT,
          fact_key TEXT,
          gap_id TEXT,
          proposal_id TEXT,
          meeting_id TEXT,
          message TEXT NOT NULL,
          details_json TEXT,
          created_at TEXT NOT NULL
        );
        """
        with self._db() as conn:
            conn.executescript(schema)
            now = _utcnow()
            conn.executemany(
                "INSERT OR IGNORE INTO agents(agent_key,label,created_at) VALUES(?,?,?)",
                [(k, label, now) for k, label in AGENTS],
            )

    def _event(
        self,
        conn: sqlite3.Connection,
        event_type: str,
        message: str,
        *,
        agent_key: Optional[str] = None,
        fact_key: Optional[str] = None,
        gap_id: Optional[str] = None,
        proposal_id: Optional[str] = None,
        meeting_id: Optional[str] = None,
        details: Any = None,
    ) -> None:
        conn.execute(
            """INSERT INTO events(event_type,agent_key,fact_key,gap_id,proposal_id,meeting_id,message,details_json,created_at)
               VALUES(?,?,?,?,?,?,?,?,?)""",
            (event_type, agent_key, fact_key, gap_id, proposal_id, meeting_id, message,
             None if details is None else _j(details), _utcnow()),
        )

    def _assert_agent(self, agent_key: str) -> str:
        key = _norm_key(agent_key)
        if key not in {a for a, _ in AGENTS}:
            raise ValueError(f"Agente desconocido: {agent_key}")
        return key

    def remember_private(
        self,
        agent_key: str,
        fact_key: str,
        value: Any,
        *,
        confidence: float = 1.0,
        source: str = "agent",
    ) -> None:
        agent_key = self._assert_agent(agent_key)
        fact_key = _norm_key(fact_key)
        if not fact_key:
            raise ValueError("fact_key vacío")
        with self._lock, self._db() as conn:
            conn.execute(
                """INSERT INTO agent_memory(agent_key,fact_key,value_json,confidence,source,scope,updated_at)
                   VALUES(?,?,?,?,?,'PRIVATE',?)
                   ON CONFLICT(agent_key,fact_key) DO UPDATE SET
                     value_json=excluded.value_json, confidence=excluded.confidence,
                     source=excluded.source, scope='PRIVATE', updated_at=excluded.updated_at""",
                (agent_key, fact_key, _j(value), _clamp01(confidence), str(source), _utcnow()),
            )

    def declare_gap(
        self,
        agent_key: str,
        fact_key: str,
        *,
        description: str = "Dato faltante",
        context: Any = None,
        priority: str = "normal",
    ) -> dict[str, Any]:
        agent_key = self._assert_agent(agent_key)
        fact_key = _norm_key(fact_key)
        if not fact_key:
            raise ValueError("fact_key vacío")
        priority = str(priority or "normal").strip().lower()

        with self._lock, self._db() as conn:
            shared = conn.execute("SELECT * FROM shared_memory WHERE fact_key=?", (fact_key,)).fetchone()
            if shared:
                current = conn.execute(
                    "SELECT value_json,scope FROM agent_memory WHERE agent_key=? AND fact_key=?",
                    (agent_key, fact_key),
                ).fetchone()
                already_synced = bool(current and current["value_json"] == shared["value_json"] and current["scope"] == "SHARED")
                self._sync_fact_to_agent(conn, agent_key, shared)
                if not already_synced:
                    self._event(
                        conn, "GAP_FILLED_FROM_SHARED",
                        f"{agent_key} pidió {fact_key}, ya estaba validado en memoria común.",
                        agent_key=agent_key, fact_key=fact_key,
                    )
                return {"status": "ALREADY_KNOWN", "fact_key": fact_key, "value": _loads(shared["value_json"])}

            gap = conn.execute(
                """SELECT * FROM gaps WHERE fact_key=? AND status IN ('OPEN','IN_REVIEW','CONFLICT')
                   ORDER BY created_at ASC LIMIT 1""",
                (fact_key,),
            ).fetchone()
            if gap:
                now = _utcnow()
                conn.executemany(
                    "INSERT OR IGNORE INTO gap_watchers(gap_id,agent_key,noted_at) VALUES(?,?,?)",
                    [(gap["gap_id"], key, now) for key, _ in AGENTS],
                )
                return {"status": gap["status"], "gap_id": gap["gap_id"], "fact_key": fact_key, "deduplicated": True}

            gap_id = _id("gap")
            conn.execute(
                """INSERT INTO gaps(gap_id,fact_key,description,context_json,priority,status,created_by,created_at)
                   VALUES(?,?,?,?,?,'OPEN',?,?)""",
                (gap_id, fact_key, str(description or "Dato faltante"), None if context is None else _j(context), priority, agent_key, _utcnow()),
            )
            now = _utcnow()
            conn.executemany(
                "INSERT INTO gap_watchers(gap_id,agent_key,noted_at) VALUES(?,?,?)",
                [(gap_id, key, now) for key, _ in AGENTS],
            )
            self._event(
                conn, "GAP_OPENED", f"{agent_key} registró el vacío {fact_key}; se compartió con los 10 agentes.",
                agent_key=agent_key, fact_key=fact_key, gap_id=gap_id,
                details={"description": description, "priority": priority, "context": context, "broadcast_to": len(AGENTS)},
            )
            return {"status": "OPEN", "gap_id": gap_id, "fact_key": fact_key, "deduplicated": False}

    def propose_discovery(
        self,
        agent_key: str,
        fact_key: str,
        value: Any,
        *,
        source: str,
        confidence: float,
        evidence: Any = None,
    ) -> dict[str, Any]:
        agent_key = self._assert_agent(agent_key)
        fact_key = _norm_key(fact_key)
        confidence = _clamp01(confidence)
        source = str(source or "").strip()
        if not fact_key:
            raise ValueError("fact_key vacío")
        if not source:
            raise ValueError("source es obligatorio para una memoria compartida")

        value_json = _j(value)
        with self._lock, self._db() as conn:
            gap = conn.execute(
                """SELECT * FROM gaps WHERE fact_key=? AND status IN ('OPEN','IN_REVIEW','CONFLICT')
                   ORDER BY created_at ASC LIMIT 1""", (fact_key,)
            ).fetchone()
            shared = conn.execute("SELECT * FROM shared_memory WHERE fact_key=?", (fact_key,)).fetchone()
            if not gap and shared and shared["value_json"] == value_json:
                self._sync_fact_to_agent(conn, agent_key, shared)
                return {"status": "ALREADY_SHARED", "fact_key": fact_key, "value": value}

            if not gap:
                current = conn.execute(
                    "SELECT value_json,source,scope FROM agent_memory WHERE agent_key=? AND fact_key=?",
                    (agent_key, fact_key),
                ).fetchone()
                duplicate_private = bool(current and current["value_json"] == value_json and current["source"] == source and current["scope"] == "PRIVATE")
                conn.execute(
                    """INSERT INTO agent_memory(agent_key,fact_key,value_json,confidence,source,scope,updated_at)
                       VALUES(?,?,?,?,?,'PRIVATE',?)
                       ON CONFLICT(agent_key,fact_key) DO UPDATE SET
                         value_json=excluded.value_json, confidence=excluded.confidence, source=excluded.source,
                         scope='PRIVATE', updated_at=excluded.updated_at""",
                    (agent_key, fact_key, value_json, confidence, source, _utcnow()),
                )
                if not duplicate_private:
                    self._event(
                        conn, "PRIVATE_FINDING", f"{agent_key} encontró {fact_key}; no había vacío colectivo abierto.",
                        agent_key=agent_key, fact_key=fact_key,
                        details={"source": source, "confidence": confidence},
                    )
                return {"status": "PRIVATE_ONLY", "fact_key": fact_key}

            # Matching an open gap: keep the discovery in the agent's local memory while the group reviews it.
            conn.execute(
                """INSERT INTO agent_memory(agent_key,fact_key,value_json,confidence,source,scope,updated_at)
                   VALUES(?,?,?,?,?,'PRIVATE',?)
                   ON CONFLICT(agent_key,fact_key) DO UPDATE SET
                     value_json=excluded.value_json, confidence=excluded.confidence, source=excluded.source,
                     scope='PRIVATE', updated_at=excluded.updated_at""",
                (agent_key, fact_key, value_json, confidence, source, _utcnow()),
            )

            if confidence < self.policy.min_candidate_confidence:
                self._event(
                    conn, "CANDIDATE_TOO_WEAK", f"Candidato para {fact_key} guardado en memoria privada; confianza insuficiente.",
                    agent_key=agent_key, fact_key=fact_key, gap_id=gap["gap_id"],
                    details={"confidence": confidence, "minimum": self.policy.min_candidate_confidence},
                )
                return {"status": "LOW_CONFIDENCE", "gap_id": gap["gap_id"], "fact_key": fact_key}

            existing = conn.execute(
                """SELECT p.*, m.meeting_id, m.status AS meeting_status
                   FROM proposals p JOIN meetings m ON m.proposal_id=p.proposal_id
                   WHERE p.gap_id=? AND p.value_json=? AND p.source=? AND p.status='REVIEW'
                   ORDER BY p.created_at DESC LIMIT 1""",
                (gap["gap_id"], value_json, source),
            ).fetchone()
            if existing:
                return {
                    "status": "MEETING_OPEN",
                    "gap_id": gap["gap_id"],
                    "proposal_id": existing["proposal_id"],
                    "meeting_id": existing["meeting_id"],
                    "deduplicated": True,
                }

            proposal_id = _id("prop")
            meeting_id = _id("meet")
            now = _utcnow()
            conn.execute(
                """INSERT INTO proposals(proposal_id,gap_id,fact_key,value_json,source,evidence_json,confidence,proposed_by,status,created_at)
                   VALUES(?,?,?,?,?,?,?,?, 'REVIEW', ?)""",
                (proposal_id, gap["gap_id"], fact_key, value_json, source,
                 None if evidence is None else _j(evidence), confidence, agent_key, now),
            )
            conn.execute(
                """INSERT INTO meetings(meeting_id,proposal_id,gap_id,status,quorum_required,accept_ratio_required,opened_at)
                   VALUES(?,?,?,'OPEN',?,?,?)""",
                (meeting_id, proposal_id, gap["gap_id"], self.policy.meeting_quorum, self.policy.accept_ratio, now),
            )
            conn.execute(
                "UPDATE gaps SET status='IN_REVIEW', discovered_by=?, last_meeting_id=? WHERE gap_id=?",
                (agent_key, meeting_id, gap["gap_id"]),
            )
            self._event(
                conn, "MEETING_OPENED",
                f"{agent_key} encontró candidato para {fact_key}; se abrió reunión grupal.",
                agent_key=agent_key, fact_key=fact_key, gap_id=gap["gap_id"],
                proposal_id=proposal_id, meeting_id=meeting_id,
                details={"source": source, "confidence": confidence},
            )
            return {
                "status": "MEETING_OPEN",
                "gap_id": gap["gap_id"],
                "proposal_id": proposal_id,
                "meeting_id": meeting_id,
                "deduplicated": False,
            }

    def submit_review(
        self,
        agent_key: str,
        *,
        meeting_id: Optional[str] = None,
        fact_key: Optional[str] = None,
        vote: str,
        confidence: float = 1.0,
        reason: str = "",
    ) -> dict[str, Any]:
        agent_key = self._assert_agent(agent_key)
        vote = str(vote or "").strip().upper()
        if vote not in VALID_VOTES:
            raise ValueError(f"vote debe ser uno de {sorted(VALID_VOTES)}")
        with self._lock, self._db() as conn:
            if meeting_id:
                meeting = conn.execute(
                    """SELECT m.*, p.fact_key, p.proposed_by FROM meetings m
                       JOIN proposals p ON p.proposal_id=m.proposal_id WHERE m.meeting_id=?""",
                    (meeting_id,),
                ).fetchone()
            else:
                key = _norm_key(fact_key)
                meeting = conn.execute(
                    """SELECT m.*, p.fact_key, p.proposed_by FROM meetings m
                       JOIN proposals p ON p.proposal_id=m.proposal_id
                       WHERE p.fact_key=? AND m.status='OPEN' ORDER BY m.opened_at DESC LIMIT 1""",
                    (key,),
                ).fetchone()
            if not meeting:
                return {"status": "NO_OPEN_MEETING"}
            if meeting["status"] != "OPEN":
                return {"status": meeting["status"], "meeting_id": meeting["meeting_id"]}
            if agent_key == meeting["proposed_by"]:
                return {"status": "PRESENTER_CANNOT_REVIEW", "meeting_id": meeting["meeting_id"]}

            previous = conn.execute(
                "SELECT vote,confidence,reason FROM reviews WHERE meeting_id=? AND agent_key=?",
                (meeting["meeting_id"], agent_key),
            ).fetchone()
            new_tuple = (vote, _clamp01(confidence), str(reason or ""))
            if previous and (previous["vote"], float(previous["confidence"]), previous["reason"]) == new_tuple:
                return self._evaluate_meeting(conn, meeting["meeting_id"])

            conn.execute(
                """INSERT INTO reviews(meeting_id,agent_key,vote,confidence,reason,created_at)
                   VALUES(?,?,?,?,?,?)
                   ON CONFLICT(meeting_id,agent_key) DO UPDATE SET
                     vote=excluded.vote, confidence=excluded.confidence,
                     reason=excluded.reason, created_at=excluded.created_at""",
                (meeting["meeting_id"], agent_key, vote, new_tuple[1], new_tuple[2], _utcnow()),
            )
            self._event(
                conn, "MEETING_REVIEW",
                f"{agent_key} votó {vote} sobre {meeting['fact_key']}.",
                agent_key=agent_key, fact_key=meeting["fact_key"], gap_id=meeting["gap_id"],
                proposal_id=meeting["proposal_id"], meeting_id=meeting["meeting_id"],
                details={"vote": vote, "confidence": new_tuple[1], "reason": new_tuple[2]},
            )
            return self._evaluate_meeting(conn, meeting["meeting_id"])

    def _evaluate_meeting(self, conn: sqlite3.Connection, meeting_id: str) -> dict[str, Any]:
        meeting = conn.execute(
            """SELECT m.*, p.fact_key,p.value_json,p.source,p.evidence_json,p.confidence,p.proposed_by,p.proposal_id
               FROM meetings m JOIN proposals p ON p.proposal_id=m.proposal_id WHERE m.meeting_id=?""",
            (meeting_id,),
        ).fetchone()
        reviews = conn.execute("SELECT * FROM reviews WHERE meeting_id=? ORDER BY created_at", (meeting_id,)).fetchall()
        directional = [r for r in reviews if r["vote"] in {"ACCEPT", "REJECT"}]
        accepts = [r for r in directional if r["vote"] == "ACCEPT"]
        rejects = [r for r in directional if r["vote"] == "REJECT"]
        quorum = len(directional)
        ratio = (len(accepts) / quorum) if quorum else 0.0

        if meeting["status"] != "OPEN":
            return {"status": meeting["status"], "meeting_id": meeting_id, "quorum": quorum, "accept_ratio": ratio}
        if quorum < meeting["quorum_required"]:
            return {
                "status": "OPEN",
                "meeting_id": meeting_id,
                "quorum": quorum,
                "quorum_required": meeting["quorum_required"],
                "accept_ratio": ratio,
            }

        now = _utcnow()
        if ratio < meeting["accept_ratio_required"]:
            conn.execute("UPDATE meetings SET status='REJECTED',closed_at=? WHERE meeting_id=?", (now, meeting_id))
            conn.execute("UPDATE proposals SET status='REJECTED',finalized_at=? WHERE proposal_id=?", (now, meeting["proposal_id"]))
            conn.execute("UPDATE gaps SET status='OPEN' WHERE gap_id=?", (meeting["gap_id"],))
            self._event(
                conn, "MEETING_REJECTED", f"La reunión rechazó el candidato para {meeting['fact_key']}.",
                fact_key=meeting["fact_key"], gap_id=meeting["gap_id"], proposal_id=meeting["proposal_id"], meeting_id=meeting_id,
                details={"quorum": quorum, "accept_ratio": ratio},
            )
            return {"status": "REJECTED", "meeting_id": meeting_id, "quorum": quorum, "accept_ratio": ratio}

        existing = conn.execute("SELECT * FROM shared_memory WHERE fact_key=?", (meeting["fact_key"],)).fetchone()
        if existing and existing["value_json"] != meeting["value_json"]:
            conn.execute("UPDATE meetings SET status='CONFLICT',closed_at=? WHERE meeting_id=?", (now, meeting_id))
            conn.execute("UPDATE proposals SET status='CONFLICT',finalized_at=? WHERE proposal_id=?", (now, meeting["proposal_id"]))
            conn.execute("UPDATE gaps SET status='CONFLICT' WHERE gap_id=?", (meeting["gap_id"],))
            self._event(
                conn, "MEMORY_CONFLICT",
                f"Conflicto en {meeting['fact_key']}: el candidato validado contradice la memoria compartida; no se sobrescribió.",
                fact_key=meeting["fact_key"], gap_id=meeting["gap_id"], proposal_id=meeting["proposal_id"], meeting_id=meeting_id,
                details={"current": _loads(existing["value_json"]), "candidate": _loads(meeting["value_json"])},
            )
            return {"status": "CONFLICT", "meeting_id": meeting_id, "quorum": quorum, "accept_ratio": ratio}

        verified_by = [r["agent_key"] for r in accepts]
        accepted_confidences = [float(r["confidence"]) for r in accepts]
        review_conf = (sum(accepted_confidences) / len(accepted_confidences)) if accepted_confidences else 0.0
        final_conf = round(min(float(meeting["confidence"]), review_conf if review_conf > 0 else float(meeting["confidence"])), 4)

        if existing:
            version = int(existing["version"]) + 1
            conn.execute(
                """UPDATE shared_memory SET confidence=?,source=?,evidence_json=?,verified_by_json=?,version=?,updated_at=?
                   WHERE fact_key=?""",
                (final_conf, meeting["source"], meeting["evidence_json"], _j(verified_by), version, now, meeting["fact_key"]),
            )
        else:
            conn.execute(
                """INSERT INTO shared_memory(fact_key,value_json,confidence,source,evidence_json,verified_by_json,version,updated_at)
                   VALUES(?,?,?,?,?,?,1,?)""",
                (meeting["fact_key"], meeting["value_json"], final_conf, meeting["source"], meeting["evidence_json"], _j(verified_by), now),
            )

        shared = conn.execute("SELECT * FROM shared_memory WHERE fact_key=?", (meeting["fact_key"],)).fetchone()
        for agent_key, _ in AGENTS:
            self._sync_fact_to_agent(conn, agent_key, shared)

        conn.execute("UPDATE meetings SET status='ACCEPTED',closed_at=? WHERE meeting_id=?", (now, meeting_id))
        conn.execute("UPDATE proposals SET status='ACCEPTED',finalized_at=? WHERE proposal_id=?", (now, meeting["proposal_id"]))
        conn.execute("UPDATE gaps SET status='RESOLVED',resolved_at=? WHERE gap_id=?", (now, meeting["gap_id"]))
        self._event(
            conn, "MEMORY_COMMITTED",
            f"Reunión aprobó {meeting['fact_key']}; dato propagado a los 10 agentes.",
            fact_key=meeting["fact_key"], gap_id=meeting["gap_id"], proposal_id=meeting["proposal_id"], meeting_id=meeting_id,
            details={"verified_by": verified_by, "confidence": final_conf, "quorum": quorum, "accept_ratio": ratio},
        )
        return {
            "status": "ACCEPTED",
            "meeting_id": meeting_id,
            "quorum": quorum,
            "accept_ratio": ratio,
            "fact_key": meeting["fact_key"],
            "value": _loads(meeting["value_json"]),
            "propagated_to": len(AGENTS),
        }

    def _sync_fact_to_agent(self, conn: sqlite3.Connection, agent_key: str, shared: sqlite3.Row) -> None:
        conn.execute(
            """INSERT INTO agent_memory(agent_key,fact_key,value_json,confidence,source,scope,updated_at)
               VALUES(?,?,?,?,?,'SHARED',?)
               ON CONFLICT(agent_key,fact_key) DO UPDATE SET
                 value_json=excluded.value_json, confidence=excluded.confidence,
                 source=excluded.source, scope='SHARED', updated_at=excluded.updated_at""",
            (agent_key, shared["fact_key"], shared["value_json"], float(shared["confidence"]), shared["source"], _utcnow()),
        )

    def ingest_reports(self, reports: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
        """Read optional memory fields emitted by existing department reports.

        Supported additions per department report:
          missing_data: ["fact.key", {"key":...,"description":...,"context":...,"priority":...}]
          memory_findings: [{"key":...,"value":...,"source":...,"confidence":0..1,"evidence":...}]
          memory_reviews: [{"meeting_id":... OR "key":...,"vote":"ACCEPT|REJECT|ABSTAIN",...}]
        """
        # Pass 1: register every gap before discoveries so agents can fill each other's gaps in the same cycle.
        for agent_key, report in reports.items():
            if _norm_key(agent_key) not in {a for a, _ in AGENTS}:
                continue
            for item in (report or {}).get("missing_data", []) or []:
                if isinstance(item, str):
                    self.declare_gap(agent_key, item)
                elif isinstance(item, Mapping) and item.get("key"):
                    self.declare_gap(
                        agent_key, item["key"], description=item.get("description", "Dato faltante"),
                        context=item.get("context"), priority=item.get("priority", "normal"),
                    )

        # Pass 2: stage discoveries and open meetings.
        for agent_key, report in reports.items():
            if _norm_key(agent_key) not in {a for a, _ in AGENTS}:
                continue
            for item in (report or {}).get("memory_findings", []) or []:
                if isinstance(item, Mapping) and item.get("key") and "value" in item and item.get("source"):
                    self.propose_discovery(
                        agent_key, item["key"], item["value"], source=item["source"],
                        confidence=item.get("confidence", 0.0), evidence=item.get("evidence"),
                    )

        # Pass 3: collect independent agent reviews. The proposing agent is excluded by policy.
        for agent_key, report in reports.items():
            if _norm_key(agent_key) not in {a for a, _ in AGENTS}:
                continue
            for item in (report or {}).get("memory_reviews", []) or []:
                if not isinstance(item, Mapping) or not item.get("vote"):
                    continue
                self.submit_review(
                    agent_key,
                    meeting_id=item.get("meeting_id"), fact_key=item.get("key"), vote=item["vote"],
                    confidence=item.get("confidence", 1.0), reason=item.get("reason", ""),
                )
        return self.snapshot()

    def get(self, agent_key: str, fact_key: str) -> Optional[dict[str, Any]]:
        agent_key = self._assert_agent(agent_key)
        fact_key = _norm_key(fact_key)
        with self._db() as conn:
            row = conn.execute(
                "SELECT * FROM agent_memory WHERE agent_key=? AND fact_key=?", (agent_key, fact_key)
            ).fetchone()
            if not row:
                return None
            return {
                "agent_key": agent_key,
                "fact_key": fact_key,
                "value": _loads(row["value_json"]),
                "confidence": float(row["confidence"]),
                "source": row["source"],
                "scope": row["scope"],
                "updated_at": row["updated_at"],
            }

    def snapshot(self) -> dict[str, Any]:
        with self._db() as conn:
            counts = {
                "shared_facts": conn.execute("SELECT COUNT(*) FROM shared_memory").fetchone()[0],
                "open_gaps": conn.execute("SELECT COUNT(*) FROM gaps WHERE status IN ('OPEN','IN_REVIEW','CONFLICT')").fetchone()[0],
                "resolved_gaps": conn.execute("SELECT COUNT(*) FROM gaps WHERE status='RESOLVED'").fetchone()[0],
                "active_meetings": conn.execute("SELECT COUNT(*) FROM meetings WHERE status='OPEN'").fetchone()[0],
                "conflicts": conn.execute("SELECT COUNT(*) FROM gaps WHERE status='CONFLICT'").fetchone()[0],
            }

            gaps = []
            for row in conn.execute(
                """SELECT g.*, (SELECT COUNT(*) FROM gap_watchers w WHERE w.gap_id=g.gap_id) AS watchers
                   FROM gaps g ORDER BY CASE g.status WHEN 'CONFLICT' THEN 0 WHEN 'IN_REVIEW' THEN 1 WHEN 'OPEN' THEN 2 ELSE 3 END,
                   g.created_at DESC LIMIT ?""", (self.policy.recent_limit,)
            ):
                gaps.append({
                    "gap_id": row["gap_id"], "fact_key": row["fact_key"], "description": row["description"],
                    "context": _loads(row["context_json"]), "priority": row["priority"], "status": row["status"],
                    "created_by": row["created_by"], "discovered_by": row["discovered_by"],
                    "watchers": row["watchers"], "last_meeting_id": row["last_meeting_id"],
                })

            meetings = []
            for row in conn.execute(
                """SELECT m.*,p.fact_key,p.value_json,p.source,p.confidence,p.proposed_by,
                   (SELECT COUNT(*) FROM reviews r WHERE r.meeting_id=m.meeting_id AND r.vote IN ('ACCEPT','REJECT')) AS quorum,
                   (SELECT COUNT(*) FROM reviews r WHERE r.meeting_id=m.meeting_id AND r.vote='ACCEPT') AS accepts,
                   (SELECT COUNT(*) FROM reviews r WHERE r.meeting_id=m.meeting_id AND r.vote='REJECT') AS rejects
                   FROM meetings m JOIN proposals p ON p.proposal_id=m.proposal_id
                   ORDER BY m.opened_at DESC LIMIT ?""", (self.policy.recent_limit,)
            ):
                q = int(row["quorum"])
                meetings.append({
                    "meeting_id": row["meeting_id"], "proposal_id": row["proposal_id"], "fact_key": row["fact_key"],
                    "candidate": _loads(row["value_json"]), "source": row["source"], "candidate_confidence": float(row["confidence"]),
                    "proposed_by": row["proposed_by"], "status": row["status"], "quorum": q,
                    "quorum_required": int(row["quorum_required"]), "accepts": int(row["accepts"]), "rejects": int(row["rejects"]),
                    "accept_ratio": (int(row["accepts"]) / q) if q else 0.0,
                    "participants_invited": len(AGENTS),
                })

            shared = []
            for row in conn.execute("SELECT * FROM shared_memory ORDER BY updated_at DESC LIMIT ?", (self.policy.recent_limit,)):
                shared.append({
                    "fact_key": row["fact_key"], "value": _loads(row["value_json"]), "confidence": float(row["confidence"]),
                    "source": row["source"], "verified_by": _loads(row["verified_by_json"], []),
                    "version": int(row["version"]), "updated_at": row["updated_at"],
                })

            agents = []
            for key, label in AGENTS:
                mem = conn.execute("SELECT COUNT(*) FROM agent_memory WHERE agent_key=?", (key,)).fetchone()[0]
                watching = conn.execute(
                    """SELECT COUNT(*) FROM gap_watchers w JOIN gaps g ON g.gap_id=w.gap_id
                       WHERE w.agent_key=? AND g.status IN ('OPEN','IN_REVIEW','CONFLICT')""", (key,)
                ).fetchone()[0]
                agents.append({"key": key, "label": label, "memory_count": int(mem), "open_gaps_known": int(watching)})

            events = []
            for row in conn.execute("SELECT * FROM events ORDER BY event_id DESC LIMIT ?", (self.policy.recent_limit,)):
                events.append({
                    "event_id": row["event_id"], "type": row["event_type"], "agent_key": row["agent_key"],
                    "fact_key": row["fact_key"], "message": row["message"], "created_at": row["created_at"],
                    "details": _loads(row["details_json"]),
                })

            return {
                "policy": {
                    "meeting_quorum": self.policy.meeting_quorum,
                    "accept_ratio": self.policy.accept_ratio,
                    "min_candidate_confidence": self.policy.min_candidate_confidence,
                    "no_silent_overwrite": True,
                },
                "counts": counts,
                "gaps": gaps,
                "meetings": meetings,
                "shared_memory": shared,
                "agents": agents,
                "events": events,
            }
