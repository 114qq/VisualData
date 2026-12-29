# VisualData 0.1 · Windows P0 handoff for #53

**Status** · Executed with artifacts. The owner can try this build now. Manual acceptance and independent review are pending.

| Role | Revision |
| --- | --- |
| Starting main | [7194058](https://github.com/114qq/VisualData/commit/71940589dad9eb58b82ce35c24534aff9ed3f761) |
| Desktop source and CI | [#93](https://github.com/114qq/VisualData/pull/93) · `8ebf2f9bea1e0c403b5a28e7b07dddc55762c37d` |
| QA scripts and pins | [#95](https://github.com/114qq/VisualData/pull/95) · `23413f9f0003d4db98f158000a4e5535aa54f69e` |
| Engineer and test operator | Codex · software verification · 2026-12-28 to 2026-12-29 |

The [assignment](https://github.com/114qq/VisualData/pull/73#issuecomment-8154102190) asks for a single source revision for Create, original PNG transfer, Read and exact-byte export. [#94](https://github.com/114qq/VisualData/issues/94) gives Windows first priority. The evidence commit adds only this directory to the QA revision. No release, PR merge or change to the M001 rev-0 format was authorized.

## Try the exact packages

| Platform | GitHub Actions artifact | Inner archive | SHA-256 of the inner archive |
| --- | --- | --- | --- |
| Windows x64 | [VisualData-P0-Windows-8ebf2f9bea1e0c403b5a28e7b07dddc55762c37d](https://github.com/114qq/VisualData/actions/runs/52322463901/artifacts/18061682211) | `VisualData-0.1-8ebf2f9bea1e-windows-x64.zip` | `2778091c6432dea2780babc9e783ffb152db8a3b8a455f52ccdda7f1a9248865` |
| Linux x86_64 | [VisualData-P0-Linux-8ebf2f9bea1e0c403b5a28e7b07dddc55762c37d](https://github.com/114qq/VisualData/actions/runs/52322463901/artifacts/18062360655) | `VisualData-0.1-8ebf2f9bea1e-linux-x86_64.tar.gz` | `0813a01ac484cf2fb3507d26b1b206c211453d44cac4e24a1bf5bf3bd4239ff7` |

Open the downloaded Actions wrapper and check SOURCE_COMMIT.txt. Verify the inner archive against the table before extracting. Authentication and unexpired artifacts are required for Actions downloads. The [archive checks](evidence/local/artifact-hashes.txt) covered all 11 artifacts from the interchange run. Each SHA-named archive matched the corresponding bundle used by the test drivers.

1. On Windows extract the whole ZIP and run VDCodePrompt.exe. Keep the PCK, codec and samples together. Read samples/binary.bin.png and compare against samples/binary.bin.
2. For your own file use Import any file. Create a card and save the verified PNG. Send it as an original file attachment. Read it on another device, export to a new filename and compare with the source. Keep the original until verified. Each card holds 0–3313 unencrypted bytes without a filename.
3. For optional offline diagnostics, use the [launchers](../../qa/desktop-self-check/README.md). Record OS, display scale, transfer route and recovered bytes in the [owner checklist](../VisualData-0.1.2-png-share/OWNER-ACCEPTANCE.md).

## Findings

- [Source ledger](evidence/replay/ledger.json) and [replay](evidence/replay/verified.txt) cover 23 cached patch transitions. Each result matched its source tree. These are tree checks only. Runtime tests ran on the final source. The [initial assertion](evidence/replay/initial-failure.txt) wrongly assumed that every #20 tail file was Markdown. There were 13 Markdown files and two HTML prototypes. The entire 61-commit tail stays out. The #40/#41 common point is c39f290. The integration retains the #73 product and restores #40 log and focus assertions. See the [map](../VisualData-0.1.2-png-share/INTEGRATION-MAP.md).
- [23 Windows source checks](evidence/local/manifest.json) passed. Six Python checks, Godot import and startup, and 15 headless scene tests exercised the [actual controls](evidence/local/test_product_workflow.txt), 640×480 and 1000×720 viewports, three languages, focus, invalid input, stale results, shutdown and existing destinations. The tests exercise UI handlers programmatically. They do not assess rendered appearance on a physical display.
- The [length sweep](evidence/local/payload-lengths.csv) used one deterministic sample per length. All 3314 allowed lengths recovered identical bytes. The 3314-byte input was rejected without producing an image. Elapsed time was 476.5 s on this run. Each length has a single fixture.
- The [standalone Windows codec](evidence/local/standalone-bridge.txt) passed eight fixtures and refusal checks. The local executable opened a responsive window. A separate 158-byte multilingual sample round-tripped using its codec. The [package control](evidence/local/package-qa.txt) succeeded twice and returned 1 on a deliberately mismatched reference. The hosted Windows and Linux [checks](evidence/hosted/qa-jobs.json) also rejected the mismatch.
- The [interchange report](evidence/interchange/report.md) had eight exact recoveries and two required rejections. Running the audit on the downloaded bundles and producer and consumer artifacts produced the same JSON. The test simulated transport by copying the unmodified PNG between hosted jobs.
- On [Windows](evidence/hosted/Windows-clipboard-reader.txt), another process read the 720×900 bitmap. Paste recovered seven bytes. One copy callback took 1.732 ms and completed after 909.668 ms. [Linux X11](evidence/hosted/Linux-clipboard-reader.txt) used an external PNG selection. Its software renderer warned that V-Sync changes were unsupported. On Linux share with Save PNG. Both runners checked two distinct SHA-256 strings. No private clipboard was used.

## Hosted runs

| Check | Jobs | Evidence |
| --- | --- | --- |
| M001 and desktop state | 2/2 | [Run 52322463859](https://github.com/114qq/VisualData/actions/runs/52322463859) |
| Windows Godot UI and export | 1/1 | [Run 52322463837](https://github.com/114qq/VisualData/actions/runs/52322463837) |
| Windows packaging | 1/1 | [Run 52322463801](https://github.com/114qq/VisualData/actions/runs/52322463801) |
| Linux packaging | 1/1 | [Run 52322463821](https://github.com/114qq/VisualData/actions/runs/52322463821) |
| Rebuild, exchange, audit and publish candidate artifacts | 5/5 | [Run 52322463901](https://github.com/114qq/VisualData/actions/runs/52322463901) |
| Isolated clipboard QA | 2/2 | [Run 52431989219](https://github.com/114qq/VisualData/actions/runs/52431989219) |
| Offline package checks and negative controls | 2/2 | [Run 52431989187](https://github.com/114qq/VisualData/actions/runs/52431989187) |

[Product jobs](evidence/hosted/product-jobs.json) and [QA jobs](evidence/hosted/qa-jobs.json) include workflow paths, runner labels, step outcomes, job IDs and links. Use the workflow at the recorded source for the commands. The jobs API exposes conclusions. Numeric exits in the manifest are for directly observed local commands. Selected hosted logs preserve the expected failure messages.

## Recheck the records

Run `python -B tools/verify_evidence.py` in this directory. The verifier checks the file inventory, sample digests, audit rows and job records. It does not rerun the desktop. [The manifest](evidence/manifest.json) gives the environment, commands, parameters and SHA-256 values. Text uses LF. Paths are redacted. The import log drops console color sequences and the launch log drops an extra blank line. Their pre-normalization hashes are in the local manifest.

To repeat the source tests, make a clean archive of the product commit with `git archive --format=zip`. Store it as source.zip alongside empty logs/ and extracted source/ directories. Set VDCODE_PYTHON to the Python environment in the manifest, PYTHONUTF8=1 and OPENBLAS_NUM_THREADS=1. Use private temporary and Godot profile directories. From source/ execute the commands in the manifest with absolute tool paths. The default Python installation lacked OpenCV, so the recorded run used a separate environment. The sweep requires a new output file. The replay tool runs from a full Git checkout with the historical objects for #20, #40 and #87 and uses a temporary index.

For the archive check, place product-jobs.json in a scratch directory. Put the original ZIPs and their matching extracted directories under owners/ for VisualData-P0-* and incoming/ for the other artifacts. Use the artifact names for the directories and add .zip for each download. Run `python -B tools/verify_archives.py <scratch> <product-sha>`. The first Windows download was interrupted. It was resumed and the complete digest checked before extraction. An earlier whitespace check also found trailing spaces in draft documentation. The committed text passed the check.

## Open gates

Clean Windows and Linux installations, physical two-device transfer, 100/125/150% display scaling, independent review and owner sign-off are pending. Linux POSIX saves still rely on hard links. Direct saves on exFAT/FAT media remain unverified. [The priority clarification](https://github.com/114qq/VisualData/pull/73#issuecomment-8154779154) leaves this as a Linux follow-up. The next platform work after Windows acceptance is Web/PWA and WeChat feasibility using the same byte fixtures. No physical experiment or optical robustness claim follows from this handoff.
