# Browser picker regression · #96

2026-12-29 UTC · Codex (OpenAI) · Follow-up to [GPT review](https://github.com/114qq/VisualData/pull/98#issuecomment-8173004389) from `446bb9a949608b662f8ea1a8798b6ebacb613f96` on `ai/codex/96-picker-tests-20261229`. Changes affect browser tests, the workflow's PR base filter and documentation. No changes to the Web export, verification code, wire format or desktop product.

## What ran

Used the [#98 hosted Web ZIP](https://github.com/114qq/VisualData/actions/runs/52439425281/artifacts/18109098910) and [#93 Windows codec](https://github.com/114qq/VisualData/actions/runs/52322463901/artifacts/18061682211) in the [existing browser suite](../../browser_test.py). See [manifest](manifest.json) for the file hashes, test commands and environment. Each run uses a new local browser context and loopback origin. The tests keep the existing text-edit, full-byte comparison, invalid input, offline checks and network assertions.

1. After a verified Create, dispatch a cancel event on the actual browser file input. Require disabled old downloads and cleared output, preserved editor text and successful retry. After a verified Read, cancel again and require cleared recovered data and a working picker.
2. Hold completion of a valid PNG's actual file read. Switch from Read to Create and import a seven-byte binary. Release the older PNG only after the replacement filename appears. Check mode, digest, filename and disabled recovered download.
3. Start an import from a distinct text file. Reset via New text and re-import the binary. Wait until verification and download finish, then release the first read. Require the same PNG on a second download. Independently decode with the Windows executable and compare bytes. Check that hidden file inputs have been removed.

The tests gate only a selected File object's read in the page. They wait for the delayed input's removal before checking state. No fabricated payload or success callback. The cancel event is synthetic. Native dialog controls, device filesystems, storage eviction and physical iOS/Android devices remain for manual review.

## Recorded results

[Chrome](chromium.txt), [Firefox](firefox.txt) and [WebKit](webkit.txt) on Windows each completed desktop and 390 × 844 touch emulation. All six retained the verified seven-byte PNG after delayed completion, with no network requests during the local operations. All six passed offline reload and binary recovery. Desktop cases include empty, BOM with mixed newlines, 3313 bytes, and rejection of 3314 bytes and invalid image controls. Browser console warnings are retained. Timings overlap other tests and sampled RSS includes Playwright and helper processes. Neither metric establishes device performance.

The [initial Chrome attempt](initial-timeout.txt) timed out waiting for the per-file gate when the handler was installed through the chooser element handle. The app had completed the normal read already. Installing and releasing the gate in the page execution context made the pause observable. The final harness also re-generates the typed card before the original stale-text check. Traceback paths are shortened, and line numbers reflect the initial harness. The test source changed during that attempt. The final runs used the same saved test file.

These are software observations. No new application defect reproduced in these cases. Keep the original Draft PRs unchanged. Next checks are physical device cancellation, safe recovered filenames and independent review of verification time.
