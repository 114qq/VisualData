# Browser picker regression · #96

2026-12-29 UTC · Codex (OpenAI) · Follow-up to [GPT review](https://github.com/114qq/VisualData/pull/98#issuecomment-8173004389) from `446bb9a949608b662f8ea1a8798b6ebacb613f96` on `ai/codex/96-picker-tests-20261229`. Changes affect browser tests, the workflow's PR base filter and documentation. No changes to the Web export, verification code, wire format or desktop product.

## What ran

Used the [#98 hosted Web ZIP](https://github.com/114qq/VisualData/actions/runs/52439425281/artifacts/18109098910) and [#93 Windows codec](https://github.com/114qq/VisualData/actions/runs/52322463901/artifacts/18061682211) in the [existing browser suite](../../browser_test.py). See [manifest](manifest.json) for the file hashes, test commands and environment. Each run uses a new local browser context and loopback origin. The tests keep the existing text-edit, full-byte comparison, invalid input, offline checks and network assertions.

1. After a verified Create, dispatch a cancel event on the actual browser file input. Require disabled old downloads and cleared output, preserved editor text and successful retry. After a verified Read, cancel again and require cleared recovered data and a working picker.
2. Hold completion of a valid PNG's actual file read. Switch from Read to Create and import a seven-byte binary. Release the older PNG only after the replacement filename appears. Check mode, digest, filename, notice, submit action and disabled recovered download. Generate a card from the replacement and verify its digest.
3. Start an import from a distinct text file. Reset via New text and re-import the binary. Wait until verification and download finish, then release the first read. Require the same PNG on a second download. Independently decode with the Windows executable and compare bytes. Check that hidden file inputs have been removed.

The tests gate only a selected File object's read in the page. They wait for the delayed input's removal before checking state. No fabricated payload or success callback. The cancel event is synthetic. Native dialog controls, device filesystems, storage eviction and physical iOS/Android devices remain for manual review.

## Recorded results

[Chrome](chromium.txt), [Firefox](firefox.txt) and [WebKit](webkit.txt) on Windows each completed desktop and 390 × 844 touch emulation. All six retained the verified seven-byte PNG after delayed completion, with no network requests during the local operations. All six passed offline reload and binary recovery. Desktop cases include empty, BOM with mixed newlines, 3313 bytes, and rejection of 3314 bytes and invalid image controls. Browser console warnings are retained. Timings overlap other tests and sampled RSS includes Playwright and helper processes. Neither metric establishes device performance.

The [initial Chrome attempt](initial-timeout.txt) timed out waiting for the per-file gate when the handler was installed through the chooser element handle. The app had completed the normal read already. Installing and releasing the gate in the page execution context made the pause observable. The final harness also re-generates the typed card before the original stale-text check. Traceback paths are shortened, and line numbers reflect the initial harness. The test source changed during that attempt. [The original passing runs](https://github.com/114qq/VisualData/tree/c8b9a7ae7f7a1cfa35ee43218a9f452969a3b4f6/web/evidence/picker) remain available. The results here use the strengthened cross-tab check described below.

## Sensitivity check

A test-only copy of the product was deliberately changed **outside the worktree**. The goal was to check that removing the two stale-request barriers really makes the regression fail. It was never served to users, committed or uploaded.

1. Archive `web` and `godot/VDCodePrompt` from the pinned #98 source above into a fresh temporary directory. In that copy only, remove the revision predicate around the JS send callback in `web/static/app.js`. In `web/godot/scripts/m001_web_file_adapter.gd` keep the five-argument length check, remove the pending request and serial checks, and take the purpose from the arriving reply. No image or verification algorithm was edited.
2. Export that temporary source with the ordinary Godot 4.6.3 Web Release template. Test the resulting isolated origin in Chrome with the #93 Windows executable. Output PCK SHA-256 `f2d7e18b0adc2febd8c175fb0a7c6eee1b4824fae2a30731ea3c04f300a2a56f`, app.js SHA-256 `96ccd9c829a8ec6a656f0dc72c3c76b08348c32452ca337d064a6dfa7afb193a`.
3. [First control](fault-before.txt) using test commit [c8b9a7a](https://github.com/114qq/VisualData/commit/c8b9a7ae7f7a1cfa35ee43218a9f452969a3b4f6) failed as expected on the late import. However its earlier cross-tab assertion let the broken build through. A 3506-byte PNG arriving after the new 3313-byte file limit took effect could produce an error with an unchanged filename.
4. Check the notice, error state and enabled action, then **generate and verify the replacement bytes** before proceeding. The [second control](fault-after.txt) against exactly the same faulty build now fails at the earlier cross-tab assertion. Both fault runs exited 1. These deliberate negative results are separate from the original product runs. No failed case was removed.

These are software observations. No new application defect reproduced in these cases. Keep the original Draft PRs unchanged. Next checks are physical device cancellation, safe recovered filenames and independent review of verification time.
