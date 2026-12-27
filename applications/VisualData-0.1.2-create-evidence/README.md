# Cancellable Create · #57 and #53

Codex, 2026-12-27 UTC. Local software checks executed on Windows 10 build 19045. Independent review pending. Branch `codex/visualdata-012-create` starts at [#59 a21b813](https://github.com/114qq/VisualData/commit/a21b8136e38c07f93982c2d4fb540802110006f4). [Implementation 4fa86f076f0d8b9bacec88a701666f51d86e3b89](https://github.com/114qq/VisualData/commit/4fa86f076f0d8b9bacec88a701666f51d86e3b89) and [evidence manifest](manifest.json).

## What changed

Reviewed the Godot UI, existing Read worker, desktop profile, CLI bridge, packaging, tests and the issue discussion. Create now stages the exact source bytes, starts the sidecar without a shell, and checks the resulting PNG on workers. The main thread polls bounded pipes, updates real phases and publishes only the current verified result. The existing bridge does the decode-back and exact byte comparison. The UI checks both payload digests, PNG length, digest, header, dimensions and decodability. This assumes a trusted bundled codec. The size check bounds loading after generation, not disk use by a malfunctioning child.

Cancel, switching to Read and shutdown revoke publication. A change of language or layout preserves the job. One retiring job may overlap a new request. A child that refuses termination at shutdown triggers a warning and retains its workspace rather than deleting under a live writer. Read now reminds users to supply the original extension. No change to the CLI, M001 or capacity.

## Responsiveness

With the same Windows sidecar, the [probe](frame-probe.gd) emits the actual Generate signal and measures intervals between SceneTree frames until a visible preview. Input sizes in order were 0, 7, 3313, 7 and 3313 bytes, with byte i equal to i modulo 256. Every row opened a preview.

| Sample | Range of per-request largest gaps | Frame waits |
| --- | ---: | ---: |
| [Base](before-repeat.txt) | 669.788–1062.666 ms | 2 |
| [Implementation](after-repeat.txt) | 6.934–7.474 ms | 100–156 |

The first [baseline](before.txt) and [development pass](after.txt) were recorded before the malformed-length guard and additional export test. Their ranges were 1117.176–1858.210 ms and 7.020–11.606 ms. Host load varied. These headless timings characterize responsiveness on one machine. They do not establish displayed FPS or faster encoding.

The [slow fixture](tests/background_create.txt) included a two-second delay, language and density changes. It ran 381 frames with a 64 ms largest gap. Cancel through observed completion and cleanup took 308 ms during delayed preparation, 517 ms during delayed launch, 7 ms with a live process and 30 ms on switching pages. Shutdown took 4 ms. The test held verified A until an empty B was published and checked that only B was available. No residual processes or workspaces were observed.

## Reproduction and evidence

- Godot 4.6.3 stable official, Python 3.10.11, NumPy 2.2.6, Pillow 12.3.0 and OpenCV 5.1.0 for source testing. The 11 [headless test logs](tests) include each exit status. Each file stem gives the test name in the command below. Require the success sentinel and reject error or failure lines even for exit 0.
- Set `VDCODE_PYTHON` to the test interpreter and `APPDATA` to a separate test profile. For the probe use the very same `VD_PROBE_CODEC` path on both revisions. Run from the respective checkout.
- Exported a clean Git archive of the implementation with the unchanged #55 Windows one-folder codec. [Release export](export.txt), [QA export](export-qa.txt), [packaged test](package-test.txt) and [ZIP extraction verification](archive.txt) all succeeded. The release PCK started and its codec recovered a new card and the packaged sample. The separate QA PCK ran the UI on matching executable hashes, System32-only PATH and fresh APPDATA. Cancellation through cleanup took 7 ms, followed by successful regeneration.
- [Rendered QA](gui-qa.txt) used OpenGL 3.3 on a GeForce RTX 2060 and a fresh capture destination. [Small Create](creating-640x480.png), [small Read](read-640x480.png), [large Create](creating-1000x720.png), [preview](preview-1000x720.png). This is automated viewport coverage. Manual desktop, print/camera and cross-package exchange remain separate checks.

```powershell
& $godot --headless --path godot/VDCodePrompt --quit-after 8500 --script "res://tests/test_$name.gd"
& $godot --headless --path godot/VDCodePrompt --script $absoluteProbe
pwsh -NoProfile -File packaging/export-godot-windows.ps1 -GodotExe $godot -CodecDirectory $codec -OutputDirectory $release
pwsh -NoProfile -File packaging/export-godot-windows.ps1 -GodotExe $godot -CodecDirectory $codec -OutputDirectory $qa -Acceptance
pwsh -NoProfile -File packaging/test-windows-desktop.ps1 -ReleaseDirectory $release -AcceptanceDirectory $qa -LogDirectory $logs
& "$qa/VDCodePrompt.console.exe" --rendering-driver opengl3 --quit-after 7000 --audio-driver Dummy
```

## Negative results and handoff

[Earlier runs](negative) are retained. In the sandbox Godot reported a root certificate store error. The approved runs outside the sandbox were clean. [Deferred focus](negative/background-create-first.txt) targeted a detached control after two rebuilds and now resolves the current selector. [A string length field](negative/background_create-types.txt) raised script errors despite a zero exit and zero reported failures. The verifier now checks field types before comparisons. Both cases are covered again in the final logs. Logs use LF, trimmed trailing whitespace and a local build path placeholder.

Next gate is [#60](https://github.com/114qq/VisualData/issues/60), two independently built desktop packages at the same revision exchanging cards. See #57 for CI runs on the PR head. This evidence covers software only.

### Linux follow-up

The first PR head [e8250b5](https://github.com/114qq/VisualData/commit/e8250b570f42985ad3b9cdb8275c20ec20838126) failed both Linux jobs despite zero assertion failures. [Log excerpts](negative/linux-waitpid.txt) show errno 10 after cancellation. [Godot 4.6.3 on Unix](https://github.com/godotengine/godot/blob/4.6.3-stable/drivers/unix/os_unix.cpp) waits for the child on successful kill. The follow-up avoids a second wait on Linux. Tests still verify exit independently using procfs, including the absence of zombies and a positive check for the current process. Windows retains polling. Local Windows rechecks of [Create](tests/background_create-reap.txt), [Read](tests/background_decode-reap.txt) and [the UI workflow](tests/product_workflow-reap.txt) passed. The original local archive and probe above refer to the implementation commit before this follow-up. See PR #61 for exact CI revisions and artifacts.
