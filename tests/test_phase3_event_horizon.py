"""Phase III (EVENT HORIZON) regression & scientific integrity tests."""

from __future__ import annotations

import json
from pathlib import Path
import zipfile

from docx import Document

from axiom.bridge import find_repo_root
from axiom.nexus_ssh import crc8, hamming74_decode, hamming74_encode


def test_hamming74_single_bit_correction_and_crc8() -> None:
    msg = [1, 0, 1, 1, 0, 1, 0, 0]
    c = crc8(msg)
    assert len(c) == 8
    coded = hamming74_encode(msg + c)
    # Flip 1 bit inside first 7-bit codeword and 1 bit inside second codeword
    corrupted = list(coded)
    corrupted[2] ^= 1
    corrupted[10] ^= 1
    dec, n_corr = hamming74_decode(corrupted)
    assert n_corr == 2
    assert dec[:8] == msg
    assert dec[8:16] == c


def test_phase3_measured_invariants_and_gw170814_closure() -> None:
    p3_path = find_repo_root() / "results" / "phase3_campaign_summary.json"
    assert p3_path.exists()
    p3 = json.loads(p3_path.read_text(encoding="utf-8"))

    # EXP-025 GW170814 exact triangle closure & PRL 2017 agreement
    lags = p3["exp_025_gw170814_closure_fix"]["matched_filter_lags_ms"]
    assert lags["triangle_closure_exact"] is True
    assert abs(lags["triangle_closure_residual_ms"]) < 1e-6
    assert abs(lags["dt_H1_minus_L1"] - 8.0) < 2.5
    assert abs(lags["dt_V1_minus_L1"] - 14.0) < 2.5

    # EXP-026 OFF-1 forensic spike discovery
    off26 = p3["exp_026_forensics_48_off1_spikes"]
    assert off26["off1_spikes_analyzed"] >= 48
    assert off26["fraction_peaking_in_top2_time_bins"] > 0.6

    # EXP-028 Real Tabby's Star Kepler Q16
    tab = p3["exp_028_historical_lab"]["real_tabbys_star_kepler_q16"]
    assert tab["max_dip_depth_pct"] > 15.0
    assert p3["exp_028_historical_lab"]["historical_reconstructions"]["frb121102_vs_peryton"]["correctly_separates_astrophysical_frb_from_peryton"]

    # EXP-035/036 NEXUS-SSH multi-seed FEC & null control
    nssh = p3["exp_035_036_037_nexus_ssh"]
    assert nssh["coupled_low_noise_summary"]["crc_pass_rate"] == 1.0
    assert nssh["coupled_low_noise_summary"]["mean_post_fec_ber"] == 0.0
    assert nssh["null_zero_crc_valid"] is True

    # EXP-049 Live 3-project integration
    assert p3["exp_049_live_3project_integration"]["end_to_end_verified"] is True


def test_desktop_word_docs_and_review_zip_open_cleanly() -> None:
    desktop_axiom = Path(r"C:\Users\Pablo - JackStar\Desktop\AXIOM")
    if not desktop_axiom.exists():
        return
    master_docx = desktop_axiom / "08_REVISION_CHATGPT" / "AXIOM_MASTER_REVIEW.docx"
    guia_docx = desktop_axiom / "11_BIBLIOTECA_SONORA" / "GUIA_DE_ESCUCHA.docx"
    review_zip = desktop_axiom / "08_REVISION_CHATGPT" / "AXIOM_REVIEW_PACKAGE.zip"
    playlist = desktop_axiom / "11_BIBLIOTECA_SONORA" / "AXIOM_TOP_SIGNALS.m3u"

    assert master_docx.exists() and master_docx.stat().st_size > 100_000
    assert guia_docx.exists() and guia_docx.stat().st_size > 20_000
    assert playlist.exists() and "#EXTM3U" in playlist.read_text(encoding="utf-8")

    d1 = Document(str(master_docx))
    assert len(d1.paragraphs) > 20 and len(d1.tables) >= 2
    d2 = Document(str(guia_docx))
    assert len(d2.paragraphs) > 10 and len(d2.tables) >= 1

    with zipfile.ZipFile(review_zip, "r") as zf:
        assert zf.testzip() is None
        names = zf.namelist()
        assert "08_REVISION_CHATGPT/AXIOM_MASTER_REVIEW.docx" in names
        assert "08_REVISION_CHATGPT/AXIOM_MASTER_REVIEW.md" in names
        assert "08_REVISION_CHATGPT/CODE_REVIEW_EXCERPTS.md" in names
