# Oddly Llama site

Open `index.html` offline. The five live pages share `data.json`, compiled into `data.js` with `python3 build.py`. Edit the shared JSON and rebuild; do not edit generated `data.js` by hand. `report-2026-11-29.html` is an intentionally preserved historical snapshot.

The 30 November 2026 snapshot includes separate v0.3d.2f and v0.3d.2f.1 TF32 NVFP4 acceptance studies, the completed v0.3d.3b backend correctness/dispatch gate (152/152 Q2-only, 936/936 MoE, 192/192 dense), and a monitored v0.3d.3c full-model comparison with four independent sessions per Q2_0 gate. Smaller prefill batches showed modest measured gains; decode was near flat. GPU utilisation and transient VRAM were unavailable, so memory characterisation remains open. Matched TF32 batched-prefill validation passed the provisional aggregate limits; the higher maximum-KL tail with Q2_0 ON keeps the feature experimental and default OFF. Inkling stays the only active optimisation target. See `HANDOVER.md` for evidence boundaries, provenance and check instructions.

The devlog keeps historical entries and dated roadmap snapshots. The latest roadmap names the four queued secondary models individually and blocks them until Inkling v0.4.5 owner acceptance. Archive source labels are provenance notes, not public links. Raw logs and source archives are not redistributed. No automatic ChatGPT workspace access, deployment or publishing is configured.

Existing styling remains provisional because no official Oddly brand assets were included. Browser rendering and accessibility require a separate manual review; the bundled checker verifies data structure and links only.
