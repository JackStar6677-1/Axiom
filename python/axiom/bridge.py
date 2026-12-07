"""Subprocess and binary float32/float64 buffer bridge to the compiled Rust axiom-cli engine."""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import numpy as np


def find_repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def find_axiom_cli() -> Path:
    root = find_repo_root()
    candidates = [
        root / "rust" / "target" / "release" / "axiom-cli.exe",
        root / "rust" / "target" / "release" / "axiom-cli",
        root / "rust" / "target" / "debug" / "axiom-cli.exe",
        root / "rust" / "target" / "debug" / "axiom-cli",
    ]
    for c in candidates:
        if c.exists():
            return c
    raise FileNotFoundError(
        "Compiled Rust binary axiom-cli not found. Run `cargo build --release` inside `rust/`."
    )


def _run_cli(args: list[str]) -> None:
    cli = find_axiom_cli()
    proc = subprocess.run([str(cli), *args], capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(
            f"axiom-cli failed (exit {proc.returncode}):\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )


def run_dedrift(
    waterfall: np.ndarray,
    fch1_mhz: float,
    foff_mhz: float,
    tsamp_sec: float,
    min_drift_hz_s: float = -2.0,
    max_drift_hz_s: float = 2.0,
    n_drift_steps: int = 161,
    top_k: int = 10,
    min_chan_sep: int = 16,
) -> dict[str, Any]:
    arr = np.ascontiguousarray(waterfall, dtype="<f4")
    if arr.ndim != 2:
        raise ValueError(f"Expected 2D waterfall (n_time, n_freq), got shape {arr.shape}")
    n_time, n_freq = arr.shape
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        bin_path = tmp_dir / "wf.bin"
        meta_path = tmp_dir / "meta.json"
        out_path = tmp_dir / "out.json"
        arr.tofile(bin_path)
        meta = {
            "n_time": int(n_time),
            "n_freq": int(n_freq),
            "fch1_mhz": float(fch1_mhz),
            "foff_mhz": float(foff_mhz),
            "tsamp_sec": float(tsamp_sec),
            "min_drift_hz_s": float(min_drift_hz_s),
            "max_drift_hz_s": float(max_drift_hz_s),
            "n_drift_steps": int(n_drift_steps),
            "top_k": int(top_k),
            "min_chan_sep": int(min_chan_sep),
        }
        meta_path.write_text(json.dumps(meta), encoding="utf-8")
        _run_cli(
            [
                "dedrift",
                "--input-bin",
                str(bin_path),
                "--meta-json",
                str(meta_path),
                "--out-json",
                str(out_path),
            ]
        )
        return json.loads(out_path.read_text(encoding="utf-8"))


def run_psd(signal: np.ndarray, sample_rate: float, fft_size: int = 1024) -> dict[str, Any]:
    arr = np.ascontiguousarray(signal, dtype="<f8").ravel()
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        bin_path = tmp_dir / "sig.bin"
        out_path = tmp_dir / "out.json"
        arr.tofile(bin_path)
        _run_cli(
            [
                "psd",
                "--input-bin",
                str(bin_path),
                "--sample-rate",
                str(float(sample_rate)),
                "--fft-size",
                str(int(fft_size)),
                "--out-json",
                str(out_path),
            ]
        )
        return json.loads(out_path.read_text(encoding="utf-8"))


def run_iq_check(
    n_bits: int = 512,
    sps: int = 16,
    carrier_hz: float = 1000.0,
    sample_rate: float = 16000.0,
    noise_std: float = 0.05,
) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        out_path = Path(tmp) / "iq.json"
        _run_cli(
            [
                "iq-check",
                "--n-bits",
                str(int(n_bits)),
                "--sps",
                str(int(sps)),
                "--carrier-hz",
                str(float(carrier_hz)),
                "--sample-rate",
                str(float(sample_rate)),
                "--noise-std",
                str(float(noise_std)),
                "--out-json",
                str(out_path),
            ]
        )
        return json.loads(out_path.read_text(encoding="utf-8"))


def run_genesis(config: dict[str, Any]) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        cfg_path = tmp_dir / "cfg.json"
        out_path = tmp_dir / "out.json"
        cfg_path.write_text(json.dumps(config), encoding="utf-8")
        _run_cli(["genesis-run", "--config-json", str(cfg_path), "--out-json", str(out_path)])
        return json.loads(out_path.read_text(encoding="utf-8"))


def run_nexus(config: dict[str, Any]) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        cfg_path = tmp_dir / "cfg.json"
        out_path = tmp_dir / "out.json"
        cfg_path.write_text(json.dumps(config), encoding="utf-8")
        _run_cli(["nexus-run", "--config-json", str(cfg_path), "--out-json", str(out_path)])
        return json.loads(out_path.read_text(encoding="utf-8"))


def run_continuum(config: dict[str, Any]) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        cfg_path = tmp_dir / "cfg.json"
        out_path = tmp_dir / "out.json"
        cfg_path.write_text(json.dumps(config), encoding="utf-8")
        _run_cli(["continuum-audit", "--config-json", str(cfg_path), "--out-json", str(out_path)])
        return json.loads(out_path.read_text(encoding="utf-8"))
