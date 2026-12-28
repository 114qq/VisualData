# Background desktop Save · #63

Codex, OpenAI, 2026-12-27 UTC. Implemented and executed with software artifacts. Independent review pending. Branch `codex/visualdata-012-save` starts at [#62 / b6fa7e2](https://github.com/114qq/VisualData/commit/b6fa7e2392ff7095bc241e8b3c820a37e0b94f36). Windows implementation under test [55dc223](https://github.com/114qq/VisualData/commit/55dc223c8feb586d2c7211dd46f97df457aa1575). [Evidence manifest](manifest.json).

## State and publication

Reviewed the two Save callbacks, shared desktop job, bridge publication logic, profile, i18n, desktop and package workflows, and the #60 interchange driver. The immutable selection snapshot belongs to the job, while UI references stay with the scene. A cancelled chooser has no writer. After selection the UI polls the job and refuses a second submission. A new Read can complete while the old save is still pending. Rebuilding a page or changing locale cannot assign an old receipt to a new result.

Both operations still call the existing no-overwrite sidecar. A successful reply must match the requested operation and exact byte count. A worker reopens the published file and compares the bytes, including the empty case. Ambiguous outcomes are reported separately and never remove the destination. An ordinary desktop close request waits for confirmation. On failure the application remains open. The tests inject the window-manager notification and observe the quit callback without stopping the test runner. Abrupt OS termination and a permanently hung filesystem are outside this guarantee.

## Observed Windows results

Official Godot 4.6.3 stable, Windows 10 build 19045. PNG and recovered-byte Save used the same x64 runtime, console launcher and bundled codec in all four rounds. The reference was the #62 Windows archive. The local candidate was exported from the implementation using that unchanged codec. [Revision and digest log](frames/probe-info.txt).

| Per-operation metric, ms | #62 median | #63 median | #62 range | #63 range |
| --- | ---: | ---: | ---: | ---: |
| File selection callback | 172.853 | 2.192 | 167.518–187.103 | 1.838–2.576 |
| Maximum gap between observed frames | 175.316 | 6.927 | 170.255–191.371 | 6.916–6.982 |
| Time through observed completion | 175.329 | 188.436 | 170.271–191.395 | 183.729–200.101 |

The UI was able to process frames while the writer ran. Median observed completion took 13.107 ms longer in this run. The sample does not isolate the cost of read-back or scheduling. This is a single host, headless timing comparison. No claim about rendered FPS, other machines or storage speed.

- Order was baseline, candidate, candidate, baseline. Each round performed four PNG saves and four original-byte saves, for 16 samples per version. Deterministic inputs were empty, 7 arbitrary bytes, 34 BOM and mixed-newline bytes, and 3313 bytes. Each round also checked 3314-byte rejection. No failed or missing samples are removed by the [summarizer](summarize.py).
- [Raw timing files](frames) cover all rounds. The same [driver](frames/exchange.gd) measured the synchronous duration of the picker signal separately from the interval through at least two process frames and an idle controller. The baseline took two frame waits and the candidate took 28–30. For reproduction, stage this driver in a copy of [ci/desktop-interop](../../ci/desktop-interop) instead of its exchange.gd, run pack.gd and use that test pack for both versions. Use one runtime and codec, change only the mounted Product.pck, and use fresh profile and fixture directories each round.
- The [1.5-second slow fixture](tests/background_save-final.txt) processed 235 frames, largest gap 55 ms. The tests include a real two-writer race, delayed and missing acknowledgements, false size or content, a missing empty output, a reply after a UI rebuild, and a late PNG receipt while an actual Read finishes. Permission denial was simulated. The missing directory, existing file and race were real filesystem cases.
- [Production export](package/export.txt) and [separate QA export](package/export-qa.txt) used matching executables. [System32-only PATH acceptance](package/package-test.txt) and [ZIP extraction](package/archive.txt) succeeded. [Rendered UI log](package/gui-save.txt) covers OpenGL 3.3 on a GeForce RTX 2060. See [Save in progress](package/saving-1000x720.png) and [small preview](package/preview-640x480.png).

## Failures and repeat runs

[First driver parse](negative/background_save-first.txt) failed due to notification constant scope and type inference. [The next fixture](negative/background_save-second.txt) produced [two receipts](negative/fixture-double-reply.txt) because the bridge had captured stdout in a default argument. The fixture now records the real bridge response before emitting it once. Duplicated receipts are a distinct rejection regression.

During the first full source run, Windows [failed to create a child process](negative/interface_language-integrated.txt) on the language test, causing five assertion failures. The OS cause remains undetermined. [Three isolated reruns](recheck) and the subsequent [complete 12-suite run](tests) passed. No retry or error suppression was added to the product or the CI tests. Log text is normalized to LF with local build, interpreter and user directories replaced by placeholders.

## Reproduction

Use Python 3.10.11 and the decoder dependencies for source tests. Each filename under tests gives the test script stem before `-final`. The suite requires a success marker, zero exit and no engine error lines. Use an isolated APPDATA for source tests. The export uses the installed official templates. Generated binaries are outside Git.

```powershell
& $godot --headless --path godot/VDCodePrompt --quit-after 8500 --script "res://tests/test_$name.gd"
pwsh -NoProfile -File packaging/export-godot-windows.ps1 -GodotExe $godot -CodecDirectory $codec -OutputDirectory $release
pwsh -NoProfile -File packaging/export-godot-windows.ps1 -GodotExe $godot -CodecDirectory $codec -OutputDirectory $qa -Acceptance
pwsh -NoProfile -File packaging/test-windows-desktop.ps1 -ReleaseDirectory $release -AcceptanceDirectory $qa -LogDirectory $logs
& "$qa/VDCodePrompt.console.exe" --rendering-driver opengl3 --quit-after 7000 --audio-driver Dummy
python applications/VisualData-0.1.2-save-evidence/summarize.py
```

Next review the publication boundary and the new cross-platform run linked on #63. Slow physical storage, manual clean desktop checks and physical card tests remain outstanding. No changes to M001, the CLI, or the underlying publication implementation.
