# P03.1.11 Web Read inspection and sampler parity

Codex handoff for [Issue #30](https://github.com/114qq/VisualData/issues/30). Base [PR #49](https://github.com/114qq/VisualData/pull/49) at `a7ce1b4c6fcb45d92c1626277641389e8249c8f9`. This branch uses the same Godot read inspector as the desktop work based on #50.

The native decoder exposes the preflighted image, number of grid-orientation checks and the single verified region in input coordinates through an optional diagnostic dictionary. A failed search has no verified region. Malformed inputs clear the old image. The read view presents the image beside the exact-byte result and clips the overlay to the viewport. The outer four modules on each edge are part of the sampling area. The angle describes the corrective counterclockwise rotation. The orange patch highlights the central-half sample window under the pointer when zoomed in.

The new stripe fixture has two center pairs, 95/96 and 159/160. The original even-length median truncated 159.5 to 159 before the existing greater-than-159 test. The initial log records decisions 0 and -1, exit 1. Keeping the fractional median yields 0 and 1, matching the Python reference. This is a grayscale sampling regression. Color conversion and image-library differences require separate comparisons.

Local environment was Windows 10 x64 19045 and Godot 4.6.3 stable. Each final suite in this folder ran via `Godot --headless --path godot/VDCodePrompt --script res://tests/<name>.gd` and exited 0. The image suite covers rotation, crop coordinates, rejected input and invalidation. The layout suite covers the two desktop tabs of the native branch. Browser verification uses the exported Web builds in the linked PR workflow. The Chromium test exercises the actual Grid button, retains a rejected blank input, checks stale-result removal and downloads exact bytes. The additional control hooks are restricted to the smoke preset.

Evidence status is executed-with-artifacts for the local suites. See SHA256SUMS and the PR for workflow results. Cross-review should check the source-space geometry, fractional median cases and invalidation through both browser picker entry points.
