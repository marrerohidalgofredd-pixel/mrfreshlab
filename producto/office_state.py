from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Mapping, Optional

from decision_council import CouncilConfig, CouncilDecision, DecisionCache, decide

DEPARTMENTS = (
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


@dataclass(frozen=True)
class DepartmentView:
    key: str
    label: str
    status: str
    activity: str
    signal: Optional[str]
    confidence: Optional[float]
    reason: str
    has_report: bool
    is_risk_authority: bool


class OfficeStateCache:
    """Builds v0.10 office snapshots while preserving v0.9 dedup behavior."""

    def __init__(self) -> None:
        self._decision_cache = DecisionCache()
        self._last_snapshot: Optional[dict[str, Any]] = None

    def build(
        self,
        reports: Mapping[str, Mapping[str, Any]],
        *,
        config: CouncilConfig = CouncilConfig(),
        weights: Optional[Mapping[str, float]] = None,
    ) -> dict[str, Any]:
        decision, recalculated = self._decision_cache.decide_if_changed(
            reports, config=config, weights=weights
        )

        # When inputs are unchanged, keep the same snapshot payload apart from the
        # recalculated flag. This mirrors the v0.9 rule: do not redo unchanged work.
        if not recalculated and self._last_snapshot is not None:
            snapshot = dict(self._last_snapshot)
            snapshot["recalculated"] = False
            return snapshot

        snapshot = build_office_snapshot(
            reports,
            config=config,
            weights=weights,
            decision=decision,
            recalculated=True,
        )
        self._last_snapshot = snapshot
        return snapshot


def _norm_status(raw: Any) -> str:
    status = str(raw or "ok").strip().lower()
    if status in {"pending", "missing", "waiting"}:
        return "pending"
    if status in {"error", "failed", "invalid"}:
        return "error"
    return "ok"


def _norm_signal(raw: Any) -> Optional[str]:
    if raw is None:
        return None
    signal = str(raw).strip().upper().replace(" ", "_")
    aliases = {"BUY": "LONG", "SELL": "SHORT", "NEUTRAL": "HOLD", "WAIT": "HOLD"}
    return aliases.get(signal, signal)


def _confidence(raw: Any) -> Optional[float]:
    if raw is None:
        return None
    try:
        value = float(raw)
    except (TypeError, ValueError):
        return None
    return round(max(0.0, min(1.0, value)), 4)


def _department_view(key: str, label: str, reports: Mapping[str, Mapping[str, Any]]) -> DepartmentView:
    if key not in reports:
        return DepartmentView(
            key=key,
            label=label,
            status="pending",
            activity="PENDIENTE",
            signal=None,
            confidence=None,
            reason="Sin informe recibido.",
            has_report=False,
            is_risk_authority=(key == "riesgo"),
        )

    report = reports.get(key) or {}
    status = _norm_status(report.get("status", "ok"))
    if status == "pending":
        activity = "PENDIENTE"
    elif status == "error":
        activity = "ERROR"
    else:
        activity = "VOTO_EMITIDO" if report.get("signal") is not None else "ANALIZANDO"

    return DepartmentView(
        key=key,
        label=label,
        status=status,
        activity=activity,
        signal=_norm_signal(report.get("signal")),
        confidence=_confidence(report.get("confidence")),
        reason=str(report.get("reason", "")).strip(),
        has_report=True,
        is_risk_authority=(key == "riesgo"),
    )


def _phase(decision: CouncilDecision) -> str:
    if decision.risk_veto:
        return "BLOCKED_BY_RISK"
    if decision.quorum < decision.quorum_required:
        return "WAITING_QUORUM"
    if decision.decision in {"LONG", "SHORT"}:
        return "DECISION_READY"
    return "NO_TRADE"


def _timeline(views: list[DepartmentView], decision: CouncilDecision) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    seq = 1
    for view in views:
        if not view.has_report:
            message = f"{view.label}: pendiente; no se inventan datos."
        elif view.status == "error":
            message = f"{view.label}: error de informe; excluido del consenso."
        elif view.status == "pending":
            message = f"{view.label}: esperando datos; excluido del consenso."
        elif view.signal:
            conf = "—" if view.confidence is None else f"{view.confidence:.0%}"
            message = f"{view.label}: voto {view.signal} ({conf})."
        else:
            message = f"{view.label}: informe recibido sin voto direccional."
        events.append({"seq": seq, "type": "department", "department": view.key, "message": message})
        seq += 1

    if decision.risk_veto:
        events.append({"seq": seq, "type": "risk", "department": "riesgo", "message": "Riesgo activó un veto: ejecución bloqueada."})
        seq += 1

    events.append({
        "seq": seq,
        "type": "council",
        "department": None,
        "message": (
            f"Council: {decision.decision} | consenso {decision.consensus_score:+.3f} | "
            f"quórum {decision.quorum}/{decision.quorum_required}."
        ),
    })
    return events


def build_office_snapshot(
    reports: Mapping[str, Mapping[str, Any]],
    *,
    config: CouncilConfig = CouncilConfig(),
    weights: Optional[Mapping[str, float]] = None,
    decision: Optional[CouncilDecision] = None,
    recalculated: bool = True,
) -> dict[str, Any]:
    """Create the v0.10 UI/API payload from real coordinator reports.

    Missing departments are shown as pending in the UI only. They are NOT added
    to the council input and therefore cannot fabricate quorum or directional votes.
    """
    decision = decision or decide(reports, config=config, weights=weights)
    views = [_department_view(key, label, reports) for key, label in DEPARTMENTS]

    execution_allowed = (
        decision.decision in {"LONG", "SHORT"}
        and not decision.risk_veto
        and decision.quorum >= decision.quorum_required
    )

    return {
        "version": "0.10",
        "mode": "PAPER_ONLY",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "phase": _phase(decision),
        "recalculated": recalculated,
        "departments": [asdict(v) for v in views],
        "council": decision.to_dict(),
        "risk_gate": {
            "veto": decision.risk_veto,
            "max_risk_pct": decision.max_risk_pct,
            "execution_allowed": execution_allowed,
            "live_orders_enabled": False,
        },
        "trade_intent": {
            "action": decision.decision if execution_allowed else "NO_TRADE",
            "confidence": decision.confidence,
            "execution_router": "PAPER_ONLY",
            "live_order": False,
        },
        "timeline": _timeline(views, decision),
    }
