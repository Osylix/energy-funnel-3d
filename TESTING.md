# Check status

- Verified: local Streamlit smoke test rendered both tabs and both Plotly charts. An eight-iteration trial wrote an energy-history column.
- [RNG isolation fix](https://github.com/Osylix/energy-funnel-3d/commit/fe247912ff796a91dff4c5e5f15f03abf96282d8): energy surface calculations no longer reset the global NumPy random stream. Nine seed/roughness combinations preserved the old surfaces exactly, while leaving global RNG state unchanged.
- Try next: visually open the app and upload [the synthetic example CSV](examples/synthetic-docking-scores.csv) in tab 2. The live browser CSV-upload/3D rendering path was not verified. The local data and chart objects are not a validation of a physical energy model.
- Streamlit reports a deprecation warning about `use_container_width`; the tested version still ran. No hosted demo has been deployed.
