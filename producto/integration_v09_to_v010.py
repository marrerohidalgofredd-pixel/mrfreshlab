"""Drop-in bridge after the existing v0.9 coordinator builds its department reports.

This module intentionally does not assume the name of the old Flask app, route,
or coordinator class. Feed it the same 10-department report dict used by v0.9.1.
"""
from decision_council import CouncilConfig
from office_state import OfficeStateCache

_office = OfficeStateCache()


def build_v010_state(department_reports: dict) -> dict:
    return _office.build(
        department_reports,
        config=CouncilConfig(
            min_quorum=5,
            long_threshold=0.25,
            short_threshold=-0.25,
        ),
    )
