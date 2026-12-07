# Debanjan Roy: GitHub profile README

**What it is:** animated SVG profile. Concept: a zoom through 30 powers of ten, from tunnelling (1 nm) to the Milky Way. Not pushed to GitHub.

## How to run
- Preview: open `preview.html`.
- Publish: create a public repo named exactly like Debanjan's username, default branch `main`, and put this folder's contents at the root (include `.github/workflows/singularity.yml`, which has to be added by hand). The first push runs the workflow and swaps sample data for his real graph.
- If the workflow can't push: repo Settings, Actions, General, Workflow permissions, Read and write.
- Rebuild panels: `python tools/build_art.py [banner logo pinout tunnel qubits fab neural milky]` (numpy)
- Rebuild rasters: `python tools/render_rasters.py hole|sky|galaxy` (numpy, scipy, pillow)

## Key files
- `tools/common.py`: palette, fonts, panel frame, ruler, DR monogram
- `tools/blackhole.py`: contribution graph panel (standard library only)
- `assets/chip-logo.png`: 1024 px logo for his profile picture. `chip-logo.svg` is the animated one.
- Fonts: Chakra Petch and JetBrains Mono (both SIL OFL), subset and embedded

## What is computed, not faked
- Tunnelling: split-step solution of the Schrodinger equation
- Neural net: trained in `build_art.py`; glow is its real activations
- Black hole: photon paths traced around a Schwarzschild hole
- Galaxy, banner sky and chip-making are illustrations

## Status
- [x] All panels, logo, README, workflow, preview
- [ ] Debanjan's username, links and email (commented block in README)
- [ ] Put singularity.yml in .github/workflows/
- [ ] Publish
