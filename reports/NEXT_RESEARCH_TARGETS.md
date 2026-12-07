# Next Research Targets & Operational Roadmap (`NEXT_RESEARCH_TARGETS.md`)

1. **Multi-Instrument Real Radio Campaigns (`Breakthrough Listen` Parkes/Murriyang + MeerKAT S3 + CHIME/FRB):**
   - Extend `AXIOM Atlas` with streaming S3 byte-range access to MeerKAT `ESO137-006` and download `BL` Parkes L-band / S-band ABACAD cadences to test true cross-telescope generalization (`GBT -> Parkes`).
   - Resolve Windows root CA bundle (`certifi` integration) to restore live `SIMBAD` and `VizieR` cone-search cross-matching when Strasbourg endpoints are online.
2. **Time-Lagged Space-Weather & Terrestrial RFI Correlation (`EXP-023b`):**
   - Replace zero-lag `GOES-18 X-ray vs Kp` with physically motivated `24–72 hour` cross-correlation lags and incorporate CME shock arrival catalogs (NASA DONKI / OMNIWeb solar wind $B_z$).
3. **Physical Hardware SDR Ingestion (`v0.3`):**
   - Connect `axiom.spectrum` to a local RTL-SDR / HackRF One receiver to capture live terrestrial RF interference waterfalls and benchmark real-world RFI classifiers against GBT X-band birdies.
4. **Apply Audited Patches Upstream (Upon Operator Authorization):**
   - Review and push the 5 audited integrity fixes from `python/axiom/ecosystem/` into `JackStar6677-1/omnisky-miner` and `JackStar6677-1/AstroControlSim`, and replace the mislabeled `vlass_sample_4565.fits` DSS plate with an authentic VLASS radio cutout.
5. **PDE-Level Symbolic Regression & 3D `wgpu` Field Acceleration:**
   - Extend `SINDyEquationDiscoverer` from coupled ODEs (`EXP-006`) to spatiotemporal PDEs ($\partial_{tt}\phi_A = F(\phi_A, \nabla^2\phi_A, \phi_B)$) and offload 3D `AXIOM Genesis` / `Nexus` grids to `wgpu` compute shaders on GPU while retaining `f64` Rust reference energy audits.
