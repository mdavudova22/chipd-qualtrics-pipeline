"""The surveys the pipeline knows about."""
from __future__ import annotations

ONCE = ("enrolment", "clinical_enrolment", "clinical_screening")
SEASONAL = ("seasonal", "retrospective")
ALL = ONCE + SEASONAL

EXPECTED_SEASONS = {1, 2, 3, 4}
