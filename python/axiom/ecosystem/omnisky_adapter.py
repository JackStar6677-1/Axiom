"""Audited adapters fixing 3 critical scientific integrity bugs discovered in omnisky-miner."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import socket
import struct
from typing import Any
import urllib.request
import zipfile

from astropy.coordinates import AltAz, EarthLocation, SkyCoord
from astropy.time import Time
import astropy.units as u
import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import brier_score_loss, roc_auc_score

from axiom.ecosystem.astrocontrol_adapter import PACKET_FMT, AstroControlProtocol


class ModelNotTrainedError(RuntimeError):
    """Raised when triage inference is attempted without real trained & validated weights."""


class CoordinateValidationError(ValueError):
    """Raised when candidate sky coordinates are missing, invalid, or below observatory horizon."""


@dataclass
class TriageModelMetadata:
    model_version: str
    trained_utc: str
    dataset_provenance: str
    n_train: int
    n_val: int
    val_roc_auc: float
    val_brier_score: float
    feature_names: list[str]
    calibrated: bool


class AuditedTriageModel:
    """
    Replaces omnisky-miner `modules/triage_nn.py` (`DeepTriageEngine`).
    BUG FIX #1: Completely eliminates `train_dummy()` random-weight initialization.
    An untrained model raises `ModelNotTrainedError` and is explicitly marked `is_ready = False`.
    Supports real training, probability calibration, metadata versioning, and abstention bounds.
    """

    def __init__(self, abstain_band: tuple[float, float] = (0.35, 0.65)) -> None:
        self.model: CalibratedClassifierCV | None = None
        self.metadata: TriageModelMetadata | None = None
        self.is_ready: bool = False
        self.abstain_band = abstain_band

    def fit(
        self,
        x_train: np.ndarray,
        y_train: np.ndarray,
        x_val: np.ndarray,
        y_val: np.ndarray,
        dataset_provenance: str,
        feature_names: list[str],
        model_version: str = "axiom-triage-2.0",
        random_state: int = 20261207,
    ) -> TriageModelMetadata:
        if len(x_train) < 20 or len(np.unique(y_train)) < 2:
            raise ValueError("Real training requires >= 20 samples across at least 2 classes.")
        base = HistGradientBoostingClassifier(
            max_depth=4, max_iter=120, learning_rate=0.06, random_state=random_state
        )
        cal = CalibratedClassifierCV(base, method="sigmoid", cv=3)
        cal.fit(x_train, y_train)

        val_probs = cal.predict_proba(x_val)[:, 1]
        val_auc = float(roc_auc_score(y_val, val_probs))
        val_brier = float(brier_score_loss(y_val, val_probs))

        self.model = cal
        self.is_ready = True
        self.metadata = TriageModelMetadata(
            model_version=model_version,
            trained_utc=datetime.now(timezone.utc).isoformat(),
            dataset_provenance=dataset_provenance,
            n_train=int(len(x_train)),
            n_val=int(len(x_val)),
            val_roc_auc=val_auc,
            val_brier_score=val_brier,
            feature_names=list(feature_names),
            calibrated=True,
        )
        return self.metadata

    def predict_calibrated(self, x: np.ndarray) -> list[dict[str, Any]]:
        if not self.is_ready or self.model is None or self.metadata is None:
            raise ModelNotTrainedError(
                "AuditedTriageModel is NOT trained. Refusing to emit dummy/random predictions."
            )
        arr = np.atleast_2d(np.asarray(x, dtype=np.float64))
        probs = self.model.predict_proba(arr)[:, 1]
        lo, hi = self.abstain_band
        out = []
        for p in probs:
            pf = float(p)
            if lo <= pf <= hi:
                decision = "ABSTAIN_UNCERTAIN"
            elif pf > hi:
                decision = "ANOMALOUS"
            else:
                decision = "BACKGROUND"
            out.append(
                {
                    "calibrated_probability": pf,
                    "decision": decision,
                    "model_version": self.metadata.model_version,
                    "val_brier_score": self.metadata.val_brier_score,
                }
            )
        return out


class AuditedObservationBridge:
    """
    Replaces omnisky-miner `modules/obs_bridge.py` (`ObservationBridge`).
    BUG FIX #2:
      - Eliminates silent default fallback coordinates (`ra=14.2, dec=19.3`).
      - Eliminates mathematically invalid fallback formula (`az=(ra+ha)%360, el=dec+45`).
      - Uses verified Astropy ICRS -> AltAz transformation with explicit UTC time,
        configurable EarthLocation (lat/lon/height_m), explicit units, and horizon enforcement.
    """

    def __init__(
        self,
        obs_lat_deg: float = -23.0292,
        obs_lon_deg: float = -67.7538,
        obs_height_m: float = 5058.0,
        min_elevation_deg: float = 15.0,
        host: str = "127.0.0.1",
        port: int = 9000,
    ) -> None:
        self.location = EarthLocation(
            lat=obs_lat_deg * u.deg, lon=obs_lon_deg * u.deg, height=obs_height_m * u.m
        )
        self.min_elevation_deg = float(min_elevation_deg)
        self.host = host
        self.port = port

    def ra_dec_to_az_el(
        self,
        ra_deg: float | None,
        dec_deg: float | None,
        obstime_utc: str | datetime | None = None,
    ) -> dict[str, Any]:
        if ra_deg is None or dec_deg is None:
            raise CoordinateValidationError("Candidate lacks RA/DEC coordinates; refusing dummy slew.")
        if not (math.isfinite(ra_deg) and math.isfinite(dec_deg)):
            raise CoordinateValidationError("Candidate RA/DEC contains NaN or Inf.")
        if not (0.0 <= ra_deg <= 360.0 and -90.0 <= dec_deg <= 90.0):
            raise CoordinateValidationError(
                f"Coordinates out of range: RA={ra_deg} deg, DEC={dec_deg} deg."
            )

        t_obs = Time(obstime_utc, scale="utc") if obstime_utc is not None else Time.now()
        coord = SkyCoord(ra=ra_deg * u.deg, dec=dec_deg * u.deg, frame="icrs")
        altaz = coord.transform_to(AltAz(obstime=t_obs, location=self.location))
        az_deg = float(altaz.az.deg)
        el_deg = float(altaz.alt.deg)
        above_horizon = el_deg >= self.min_elevation_deg
        return {
            "ra_deg": float(ra_deg),
            "dec_deg": float(dec_deg),
            "frame": "ICRS",
            "obstime_utc": t_obs.isot + "Z",
            "azimuth_deg": az_deg,
            "elevation_deg": el_deg,
            "above_horizon": above_horizon,
            "min_elevation_deg": self.min_elevation_deg,
        }

    def prepare_followup_packet(
        self,
        candidate_info: dict[str, Any],
        antenna_id: int = 0,
        obstime_utc: str | datetime | None = None,
    ) -> tuple[bytes, dict[str, Any]]:
        ra_deg = candidate_info.get("ra_deg")
        if ra_deg is None and candidate_info.get("ra_hours") is not None:
            ra_deg = float(candidate_info["ra_hours"]) * 15.0
        dec_deg = candidate_info.get("dec_deg")

        pointing = self.ra_dec_to_az_el(ra_deg, dec_deg, obstime_utc=obstime_utc)
        if not pointing["above_horizon"]:
            raise CoordinateValidationError(
                f"Target below minimum elevation ({pointing['elevation_deg']:.2f} deg < {self.min_elevation_deg} deg)."
            )
        pkt = AstroControlProtocol.pack_move(antenna_id, pointing["azimuth_deg"], pointing["elevation_deg"])
        return pkt, pointing

    def send_slew_if_reachable(self, packet: bytes, timeout_s: float = 1.5) -> bool:
        if len(packet) != struct.calcsize(PACKET_FMT):
            raise ValueError("Invalid packet length.")
        try:
            with socket.create_connection((self.host, self.port), timeout=timeout_s) as s:
                s.sendall(packet)
            return True
        except OSError:
            return False


@dataclass
class BackupResult:
    status: str  # LOCAL_ARCHIVE_ONLY | PUBLISHED_TO_IPFS | PUBLISH_FAILED | REMOTE_VERIFIED
    archive_path: str
    archive_sha256: str
    archive_size_bytes: int
    cid: str | None
    remote_verified: bool
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class AuditedIPFSBackup:
    """
    Replaces omnisky-miner `modules/ipfs_backup.py` (`IPFSBackupEngine`).
    BUG FIX #3:
      - Eliminates fictitious `"Qm" + sha256[:44]` mock CID generation.
      - Never auto-publishes remotely unless `authorize_remote_publish=True` is explicitly passed.
      - Distinguishes LOCAL_ARCHIVE_ONLY, PUBLISHED_TO_IPFS, PUBLISH_FAILED, and REMOTE_VERIFIED.
    """

    def __init__(self, backup_dir: Path, api_url: str = "http://127.0.0.1:5001/api/v0/add") -> None:
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self.api_url = api_url

    def create_archive(
        self,
        event_id: str,
        file_paths: list[Path],
        metadata: dict[str, Any] | None = None,
        authorize_remote_publish: bool = False,
    ) -> BackupResult:
        valid = [Path(p) for p in file_paths if Path(p).exists()]
        if not valid:
            raise FileNotFoundError("No valid evidence files provided for archive.")

        zip_path = self.backup_dir / f"evidence_{event_id}.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for p in valid:
                zf.write(p, p.name)
            if metadata is not None:
                zf.writestr("metadata.json", json.dumps(metadata, indent=2, default=str))

        sha = hashlib.sha256(zip_path.read_bytes()).hexdigest()
        size = zip_path.stat().st_size

        if not authorize_remote_publish:
            return BackupResult(
                status="LOCAL_ARCHIVE_ONLY",
                archive_path=str(zip_path),
                archive_sha256=sha,
                archive_size_bytes=size,
                cid=None,
                remote_verified=False,
            )

        # Explicit remote publish attempt — NEVER fabricates a mock CID on failure
        try:
            req = urllib.request.Request(self.api_url, data=zip_path.read_bytes(), method="POST")
            with urllib.request.urlopen(req, timeout=5) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    cid = data.get("Hash")
                    if cid:
                        return BackupResult(
                            status="PUBLISHED_TO_IPFS",
                            archive_path=str(zip_path),
                            archive_sha256=sha,
                            archive_size_bytes=size,
                            cid=str(cid),
                            remote_verified=False,
                        )
            return BackupResult(
                status="PUBLISH_FAILED",
                archive_path=str(zip_path),
                archive_sha256=sha,
                archive_size_bytes=size,
                cid=None,
                remote_verified=False,
                error="IPFS API returned non-200 or missing Hash.",
            )
        except Exception as exc:
            return BackupResult(
                status="PUBLISH_FAILED",
                archive_path=str(zip_path),
                archive_sha256=sha,
                archive_size_bytes=size,
                cid=None,
                remote_verified=False,
                error=str(exc),
            )
