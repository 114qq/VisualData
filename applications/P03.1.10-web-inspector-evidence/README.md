# P03.1.10 Web card inspection

[Issue #30](https://github.com/114qq/VisualData/issues/30) · Baseline `51db1ff7b7f108dfa7c467ff8498b26f42191ef7` from [PR #45](https://github.com/114qq/VisualData/pull/45).

Generate opens a dedicated Inspect tab in the Godot Web export. Fit and 1:1 presets, pointer-centered wheel zoom, panning and source-pixel RGB use a shared Godot control. The original generated PNG buffer is retained for an explicit Download PNG click. The inspector changes the view transform and samples the source image.

The navigation follows standard raster-tool patterns for fit, original scale and panning. [Photoshop zoom](https://helpx.adobe.com/photoshop/desktop/get-started/learn-the-basics/zoom-images.html) · [Photoshop navigation](https://helpx.adobe.com/photoshop/desktop/get-started/learn-the-basics/navigate-and-pan-images.html) · [GIMP zoom](https://docs.gimp.org/3.2/en_GB/gimp-view-zoom.html).

Local Windows 10 x64 and Godot 4.6.3 runs include `--headless --path godot/VDCodePrompt --script res://tests/test_card_image_inspector.gd` and the desktop-scene script startup sanity check. The CI script checks the exported Web flow in Chromium with real canvas wheel and Download PNG interactions, then sends the downloaded image back through Read and compares the recovered file to the original input. Browser evidence belongs to the linked workflow for the PR. Mobile packaging and mobile browser interaction need their own acceptance.
