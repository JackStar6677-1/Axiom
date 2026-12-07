"""JackStar Observatory Ecosystem: Audited adapters uniting OmniSky Miner, AstroControlSim, and AXIOM."""

from __future__ import annotations

from typing import Any

_EXPORTS = {
    "PACKET_FMT": ("axiom.ecosystem.astrocontrol_adapter", "PACKET_FMT"),
    "PACKET_SIZE": ("axiom.ecosystem.astrocontrol_adapter", "PACKET_SIZE"),
    "AstroControlProtocol": ("axiom.ecosystem.astrocontrol_adapter", "AstroControlProtocol"),
    "AsyncAstroControlClient": ("axiom.ecosystem.astrocontrol_adapter", "AsyncAstroControlClient"),
    "VirtualArray50": ("axiom.ecosystem.astrocontrol_adapter", "VirtualArray50"),
    "EvidenceOrigin": ("axiom.ecosystem.contracts", "EvidenceOrigin"),
    "InvestigationStatus": ("axiom.ecosystem.contracts", "InvestigationStatus"),
    "JackStarEvent": ("axiom.ecosystem.contracts", "JackStarEvent"),
    "AuditedIPFSBackup": ("axiom.ecosystem.omnisky_adapter", "AuditedIPFSBackup"),
    "AuditedObservationBridge": ("axiom.ecosystem.omnisky_adapter", "AuditedObservationBridge"),
    "AuditedTriageModel": ("axiom.ecosystem.omnisky_adapter", "AuditedTriageModel"),
    "CoordinateValidationError": ("axiom.ecosystem.omnisky_adapter", "CoordinateValidationError"),
    "ModelNotTrainedError": ("axiom.ecosystem.omnisky_adapter", "ModelNotTrainedError"),
}

__all__ = sorted(_EXPORTS.keys())


def __getattr__(name: str) -> Any:
    if name in _EXPORTS:
        import importlib

        mod_name, attr_name = _EXPORTS[name]
        mod = importlib.import_module(mod_name)
        return getattr(mod, attr_name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
