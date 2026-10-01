from __future__ import annotations

from pathlib import Path
from typing import Optional

from decision_council import CouncilConfig
from memory_network import MemoryNetwork, MemoryPolicy
from office_state import OfficeStateCache


class MrfreshV011:
    """v0.11 coordinator facade: decision flow + persistent collective memory."""

    def __init__(self, db_path: str | Path, *, memory_policy: MemoryPolicy = MemoryPolicy()) -> None:
        self.office = OfficeStateCache()
        self.memory = MemoryNetwork(db_path, policy=memory_policy)

    def build_state(self, department_reports: dict) -> dict:
        memory_state = self.memory.ingest_reports(department_reports)
        state = self.office.build(
            department_reports,
            config=CouncilConfig(min_quorum=5, long_threshold=0.25, short_threshold=-0.25),
        )
        state["version"] = "0.11"
        state["memory_network"] = memory_state
        state["architecture"] = {
            "decision_flow": "10 agentes -> Council -> Risk Gate -> Trade Intent",
            "memory_flow": "memoria individual -> vacio -> hallazgo -> reunion -> memoria compartida -> propagacion",
            "live_orders_enabled": False,
        }
        return state


_default_app: Optional[MrfreshV011] = None


def build_v011_state(department_reports: dict, *, db_path: str | Path = "data/mrfresh_memory.db") -> dict:
    global _default_app
    resolved = Path(db_path)
    if _default_app is None or _default_app.memory.db_path != resolved:
        _default_app = MrfreshV011(resolved)
    return _default_app.build_state(department_reports)
