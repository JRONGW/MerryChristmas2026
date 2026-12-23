# VIXTORLAB / DATAESPRESSO — Tropical Christmas 2026

Interactive Three.js landscape scenario. The original GLB is procedurally reconstructed from the supplied concept image, not a photogrammetric or image-to-mesh conversion. No third-party models are required. The rendered aesthetic is a simplified architectural miniature, not an exact reproduction of the illustration.

## Run locally (Windows / macOS / Linux)

1. Extract this ZIP into a folder.
2. Open a terminal in the folder (the directory containing `index.html`).
3. Run `python -m http.server 8000` (Windows can use `py -m http.server 8000`).
4. Open `http://localhost:8000` in a WebGL-enabled browser.

Three.js r170 and its two add-ons are loaded from jsDelivr. Internet access is needed for these libraries; the GLB, texture and design reference are local. Opening index.html directly via file:// is not recommended, because GLTFLoader needs HTTP access. A concept image is displayed if the 3D dependencies fail to load.

For offline use, obtain `three@0.170.0` from npm, copy `node_modules/three/build/three.module.js`, `three.core.js` if present, and the entire `node_modules/three/examples/jsm/` folder into `vendor/three/` preserving their relative layout, then change the two import-map URLs in index.html to `./vendor/three/build/three.module.js` and `./vendor/three/examples/jsm/`. Do not move the examples subdirectories independently because they contain relative imports.

## Features
- A square 12 × 12 world-unit terrain cutaway, half water and half beach.
- True orthographic isometric default camera (equal XYZ offset; 45° azimuth, 35.264° elevation); ISO button resets it. Drag to orbit, scroll/pinch or buttons to zoom.
- Three staggered rows at increasing heights of equal-sized tetrahedral concrete wave breakers, with seeded random rotations and offsets. No detached corner piles. This is a visual design, not an engineered coastal defense simulation.
- Procedural caustic texture embedded in GLB, with moving UVs and mild surface movement in the web viewer.
- Christmas cottage, fir ornaments and gifts, tropical plants, striped umbrella and chairs.
- Santa in a summer outfit, walking toward a child, gifting, and returning in a 12-second loop. Animation is baked into GLB node tracks; the model opens in Blender and other glTF viewers. The delivered gift appears at the handover. Water movement is web-only.
- Pause, rotate, reset ISO, zoom, and GLB link. Respects reduced-motion preference for initial playback.
- White page, restrained color, uppercase branding. Terminal Grotesque is requested in CSS but the font itself is not bundled; add a licensed WOFF2 and enable the commented font-face rule in style.css. Otherwise the system fallback is used.

## Deploy
Upload `index.html`, `style.css`, `main.js` and the `assets/` folder to a static host (e.g. GitHub Pages, Render Static Site or Netlify). There is no backend or build step. Keep paths relative. On Render, select Static Site, leave build command empty if supported (otherwise use `echo ready`), and set publish directory to `.`.

## Edit / rebuild
`assets/christmas-coast.glb` is the reusable 3D asset. Import it into Blender via File > Import > glTF 2.0. Individual nodes are grouped by landscape elements. `tools/build_model.py` generates the same GLB deterministically. Run `pip install numpy scipy trimesh Pillow`, then `python tools/build_model.py`. `main.js` controls lighting, camera, animation playback and water; `style.css` controls the website layout.

## Verification
The GLB is generated and can be parsed without network. JavaScript syntax was checked locally. Browser visual rendering could not be verified in the build environment because external CDN/network access was unavailable. Test locally before publishing.
