# Debanjan Roy: GitHub profile README (v3, realistic)

**What it is:** animated SVG profile, live at github.com/debanjannnn05/debanjannnn05. A zoom through 30 powers of ten, from tunnelling (1 nm) to the Milky Way. In v3 every panel is a path-traced or physically computed photo, with light, movement and text layered on top as SVG.

## How to run
- Preview: open `preview.html`.
- Publish: upload everything in this folder to the repo root on `main`, in one commit. Leave the live `.github/workflows/singularity.yml` alone: it redraws the black hole daily and on every push.
- When an image is replaced later, raise its `?v=` in README.
- Rebuild panels: `python tools/build_art.py [banner pinout tunnel qubits fab neural milky plates]` (numpy only for neural). Black hole: `python tools/blackhole.py` (sample data without a token).
- Re-render (pip install bpy opencv-python OpenEXR shapely cairocffi fonttools, about 90 min on 2 cores): `scene_banner.py board|title`, `scene_pinout.py`, `scene_tunnel.py base 1` and `all .6667`, `scene_qubits.py`, `scene_silicon.py base|chip|boule|head|die|print`, `scene_neural.py`, `scene_tiles.py`, `scene_extras.py plates|logo`. Then `comp.py <panel>`, then `build_art.py`.
- Sky, galaxy and hole are C programs (`sky.c`, `galaxy.c`, `hole.c`). Compile line is at the top of each; put the binaries in `work/`.

## Key files
- `tools/lib3d.py`: Blender kit (materials, shapes, light groups, denoise, film look). `tools/parts3d.py`: DR chip, circuit board, components.
- `tools/comp.py`: raw renders to WebP layers. `tools/build_art.py`: layers to SVG; his roles, tools and builds are at the top.
- `tools/net.py`: the trained 35-12-9 network. `tools/common.py`: palette, fonts, panel frame, ruler.
- `tools/layers.zip`: every rendered layer. Only the layers the daily workflow needs are loose in `assets/raster`.
- `assets/chip-logo.png`: 1024 px chip portrait, for a profile picture.

## What is computed, not faked
- Tunnelling: exact 2-D solution of the Schrodinger equation, 96 frames, used as the liquid's surface
- Black hole: photon paths around a Schwarzschild hole, with Doppler shift and lensed stars
- Wafer colours: grating equation per block. Neural lamps: real activations, 99.4% on noisy letters
- Galaxy and banner sky: procedural starlight with dust extinction (illustrations, not photos)

## Status
- [x] All 8 panels, two contact plates (replace the flat badges), chip portrait, README
- [x] Checked in Chrome, Firefox and WebKit (Safari's engine)
- [ ] Upload to GitHub
- [ ] Debanjan to confirm tools: Arduino, Verilog, Python

## Next steps
- After upload, check that the "Feed the black hole" action went green. Unused and safe to delete on GitHub: `scripts/`, `SETUP.md`, root `singularity.yml`, `assets/quantum-neural.svg`, `assets/chip-logo.svg`, and `galaxy.jpg`, `hole-sheet.jpg`, `sky.jpg` in `assets/raster/`.
