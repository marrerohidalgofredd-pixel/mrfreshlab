from __future__ import annotations

from dataclasses import dataclass, asdict
from hashlib import sha256
from typing import Any, Dict, Iterable, Mapping, Optional
import json

VALID_SIGNALS = {"LONG", "SHORT", "HOLD", "NO_TRADE"}


@dataclass(frozen=True)
class CouncilConfig:
    min_quorum: int = 5
    long_threshold: float = 0.25
    short_threshold: float = -0.25
    default_weight: float = 1.0
    risk_department_names: tuple[str, ...] = ("riesgo", "risk")


@dataclass(frozen=True)
class Vote:
    department: str
    signal: str
    confidence: float
    weight: float
    contribution: float
    reason: str


@dataclass(frozen=True)
class CouncilDecision:
    decision: str
    confidence: float
    consensus_score: float
    quorum: int
    quorum_required: int
    risk_veto: bool
    max_risk_pct: Optional[float]
    reasons: tuple[str, ...]
    pending_departments: tuple[str, ...]
    error_departments: tuple[str, ...]
    votes: tuple[Vote, ...]
    input_hash: str

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["votes"] = [asdict(v) for v in self.votes]
        return data


def _clamp01(value: Any) -> float:
    try:
        f = float(value)
    except (TypeError, ValueError):
        return 0.0
    return max(0.0, min(1.0, f))


def _normalized_signal(raw: Any) -> str:
    if raw is None:
        return "NO_TRADE"
    s = str(raw).strip().upper().replace(" ", "_")
    aliases = {
        "BUY": "LONG",
        "SELL": "SHORT",
        "NEUTRAL": "HOLD",
        "WAIT": "HOLD",
        "NONE": "NO_TRADE",
        "NO TRADE": "NO_TRADE",
    }
    s = aliases.get(s, s)
    return s if s in VALID_SIGNALS else "NO_TRADE"


def _canonical_hash(reports: Mapping[str, Any]) -> str:
    payload = json.dumps(reports, sort_keys=True, ensure_ascii=False, default=str, separators=(",", ":"))
    return sha256(payload.encode("utf-8")).hexdigest()


def _status(report: Mapping[str, Any]) -> str:
    return str(report.get("status", "ok")).strip().lower()


def _risk_veto_from_report(report: Mapping[str, Any]) -> bool:
    if report.get("risk_veto") is True:
        return True
    if report.get("allow_trade") is False:
        return True
    if report.get("kill_switch") is True:
        return True
    return False


def decide(
    reports: Mapping[str, Mapping[str, Any]],
    *,
    config: CouncilConfig = CouncilConfig(),
    weights: Optional[Mapping[str, float]] = None,
) -> CouncilDecision:
    """Combine department outputs without inventing missing market data.

    Expected per-department fields are intentionally small and permissive:
      status: ok|pending|error
      signal: LONG|SHORT|HOLD|NO_TRADE (BUY/SELL aliases accepted)
      confidence: 0..1
      reason: free text
      risk_veto / allow_trade / kill_switch: explicit risk controls
      max_risk_pct: optional explicit risk cap

    Unknown/missing fields never create a synthetic vote. Pending/error reports are
    preserved in the audit trail and excluded from consensus.
    """
    weights = weights or {}
    input_hash = _canonical_hash(reports)

    votes: list[Vote] = []
    pending: list[str] = []
    errors: list[str] = []
    reasons: list[str] = []
    max_risks: list[float] = []
    risk_veto = False

    risk_names = {name.lower() for name in config.risk_department_names}

    for department, raw_report in reports.items():
        report = raw_report or {}
        st = _status(report)
        if st in {"pending", "missing", "waiting"}:
            pending.append(department)
            continue
        if st in {"error", "failed", "invalid"}:
            errors.append(department)
            continue

        dep_lower = department.lower()
        explicit_veto = _risk_veto_from_report(report)
        if explicit_veto and (dep_lower in risk_names or report.get("risk_authority") is True):
            risk_veto = True
            reasons.append(f"Veto de riesgo explícito: {department}")

        if report.get("max_risk_pct") is not None:
            try:
                val = float(report["max_risk_pct"])
                if val >= 0:
                    max_risks.append(val)
            except (TypeError, ValueError):
                pass

        signal = _normalized_signal(report.get("signal"))
        if signal == "NO_TRADE":
            # A department with no actionable signal is recorded but does not
            # create directional pressure in the consensus.
            continue

        confidence = _clamp01(report.get("confidence", 0.0))
        if confidence <= 0:
            continue
        try:
            weight = float(weights.get(department, config.default_weight))
        except (TypeError, ValueError):
            weight = config.default_weight
        if weight <= 0:
            continue

        direction = 1.0 if signal == "LONG" else -1.0 if signal == "SHORT" else 0.0
        contribution = direction * confidence * weight
        reason = str(report.get("reason", "")).strip()
        votes.append(Vote(department, signal, confidence, weight, contribution, reason))

    quorum = len(votes)
    max_risk_pct = min(max_risks) if max_risks else None

    if risk_veto:
        return CouncilDecision(
            decision="NO_TRADE",
            confidence=1.0,
            consensus_score=0.0,
            quorum=quorum,
            quorum_required=config.min_quorum,
            risk_veto=True,
            max_risk_pct=max_risk_pct,
            reasons=tuple(reasons or ["Bloqueo explícito del departamento de riesgo."]),
            pending_departments=tuple(sorted(pending)),
            error_departments=tuple(sorted(errors)),
            votes=tuple(votes),
            input_hash=input_hash,
        )

    if quorum < config.min_quorum:
        reasons.append(f"Quórum insuficiente: {quorum}/{config.min_quorum}. No se inventan votos faltantes.")
        return CouncilDecision(
            decision="NO_TRADE",
            confidence=0.0,
            consensus_score=0.0,
            quorum=quorum,
            quorum_required=config.min_quorum,
            risk_veto=False,
            max_risk_pct=max_risk_pct,
            reasons=tuple(reasons),
            pending_departments=tuple(sorted(pending)),
            error_departments=tuple(sorted(errors)),
            votes=tuple(votes),
            input_hash=input_hash,
        )

    total_weighted_conf = sum(v.confidence * v.weight for v in votes)
    score = 0.0 if total_weighted_conf == 0 else sum(v.contribution for v in votes) / total_weighted_conf
    directional_confidence = min(1.0, abs(score))

    if score >= config.long_threshold:
        decision = "LONG"
    elif score <= config.short_threshold:
        decision = "SHORT"
    else:
        decision = "NO_TRADE"

    reasons.append(f"Consenso ponderado: {score:.3f} con {quorum} votos válidos.")
    if decision == "NO_TRADE":
        reasons.append("El consenso no supera el umbral direccional configurado.")

    return CouncilDecision(
        decision=decision,
        confidence=directional_confidence,
        consensus_score=score,
        quorum=quorum,
        quorum_required=config.min_quorum,
        risk_veto=False,
        max_risk_pct=max_risk_pct,
        reasons=tuple(reasons),
        pending_departments=tuple(sorted(pending)),
        error_departments=tuple(sorted(errors)),
        votes=tuple(votes),
        input_hash=input_hash,
    )


class DecisionCache:
    """Tiny in-memory dedup helper for the v0.9 'do not repeat unchanged work' rule."""

    def __init__(self) -> None:
        self._last_hash: Optional[str] = None
        self._last_decision: Optional[CouncilDecision] = None

    def decide_if_changed(
        self,
        reports: Mapping[str, Mapping[str, Any]],
        *,
        config: CouncilConfig = CouncilConfig(),
        weights: Optional[Mapping[str, float]] = None,
    ) -> tuple[CouncilDecision, bool]:
        current_hash = _canonical_hash(reports)
        if current_hash == self._last_hash and self._last_decision is not None:
            return self._last_decision, False
        result = decide(reports, config=config, weights=weights)
        self._last_hash = current_hash
        self._last_decision = result
        return result, True
