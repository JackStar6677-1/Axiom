"""Pytest configuration: graceful skip when Rust axiom-cli is absent locally, strict failure in CI."""

from __future__ import annotations

import os

import pytest

from axiom.bridge import find_axiom_cli


def _has_rust_cli() -> bool:
    try:
        find_axiom_cli()
        return True
    except FileNotFoundError:
        return False


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    if _has_rust_cli():
        return
    # In CI or strict verification mode, never silently skip Rust-dependent tests.
    if os.environ.get("AXIOM_REQUIRE_RUST", "").strip().lower() in {"1", "true", "yes"}:
        return

    skip_rust = pytest.mark.skip(
        reason=(
            "Rust binary `axiom-cli` not found. Build with `cd rust && cargo build --release`, "
            "place a prebuilt binary in `bin/`, or set AXIOM_REQUIRE_RUST=1 to fail instead of skipping."
        )
    )
    for item in items:
        if "requires_rust" in item.keywords:
            item.add_marker(skip_rust)
