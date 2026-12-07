"""Versioned JackStar Observatory event & epistemic classification contracts."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any
import uuid


class EvidenceOrigin(str, Enum):
    REAL_OBSERVATION = "REAL_OBSERVATION"
    REAL_OBS_WITH_SYNTHETIC_INJECTION = "REAL_OBS_WITH_SYNTHETIC_INJECTION"
    PHYSICAL_SIMULATION = "PHYSICAL_SIMULATION"
    SIMULATED_INSTRUMENT = "SIMULATED_INSTRUMENT"
    PUBLISHED_REPRODUCTION = "PUBLISHED_REPRODUCTION"
    TEST_DATA = "TEST_DATA"


class InvestigationStatus(str, Enum):
    KNOWN_PHENOMENON = "KNOWN_PHENOMENON"
    IDENTIFIED_INTERFERENCE = "IDENTIFIED_INTERFERENCE"
    INSTRUMENTAL_ARTIFACT = "INSTRUMENTAL_ARTIFACT"
    STATISTICAL_FLUCTUATION = "STATISTICAL_FLUCTUATION"
    UNRESOLVED_ANOMALY = "UNRESOLVED_ANOMALY"
    PRIORITY_FOLLOWUP_CANDIDATE = "PRIORITY_FOLLOWUP_CANDIDATE"
    DISCARDED_RESULT = "DISCARDED_RESULT"


@dataclass
class JackStarEvent:
    """Common versioned event bus message across OmniSky Miner, AstroControlSim, and AXIOM."""

    event_type: str  # OBSERVATION | CANDIDATE | HYPOTHESIS | EXPERIMENT | RESULT | FOLLOWUP_REQUEST
    source_system: str  # OMNISKY_MINER | ASTROCONTROLSIM | AXIOM_CORE | AXIOM_DISCOVERY
    evidence_origin: EvidenceOrigin
    payload: dict[str, Any]
    schema_version: str = "1.0.0"
    event_id: str = field(default_factory=lambda: f"JSO-{uuid.uuid4().hex[:12].upper()}")
    timestamp_utc: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    investigation_status: InvestigationStatus | None = None

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["evidence_origin"] = self.evidence_origin.value
        d["investigation_status"] = (
            self.investigation_status.value if self.investigation_status is not None else None
        )
        return d

    def validate(self) -> None:
        if self.source_system == "ASTROCONTROLSIM" and self.evidence_origin == EvidenceOrigin.REAL_OBSERVATION:
            raise ValueError(
                "Scientific integrity violation: AstroControlSim outputs cannot be tagged as REAL_OBSERVATION."
            )
        if not self.event_type or not isinstance(self.payload, dict):
            raise ValueError("Invalid JackStarEvent structure.")
