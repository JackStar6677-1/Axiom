.PHONY: help setup build test test-rust test-python audit start stop status campaign exe clean

CARGO_JOBS ?= 4
PYTHON ?= uv run python

help:
	@echo "PROJECT AXIOM — Cross-Platform Operational Targets"
	@echo "  make setup       Install Python dependencies via uv sync"
	@echo "  make build       Compile Rust axiom-cli release binary"
	@echo "  make test        Run Rust tests (7/7) + strict Python pytest (26/26)"
	@echo "  make audit       Run 26/26 scientific & mathematical invariant audit"
	@echo "  make start       Start AstroControl TCP (:9000) & Observatory Web (:8765)"
	@echo "  make status      Show observatory service status, binary & dataset manifest"
	@echo "  make stop        Stop local observatory background processes cleanly"
	@echo "  make campaign    Re-run Phase III EVENT HORIZON campaign & Auditory Lab"

setup:
	uv sync

build:
	cd rust && CARGO_BUILD_JOBS=$(CARGO_JOBS) cargo build --release

test-rust:
	cd rust && CARGO_BUILD_JOBS=$(CARGO_JOBS) cargo test --release

test-python:
	AXIOM_REQUIRE_RUST=1 uv run pytest -v

test: test-rust test-python

audit:
	uv run axiom audit

start:
	bash scripts/start_observatory.sh

status:
	bash scripts/status_observatory.sh

stop:
	bash scripts/stop_observatory.sh

campaign:
	$(PYTHON) scripts/run_phase3_campaign.py

clean:
	rm -rf dist build *.spec .pytest_cache
