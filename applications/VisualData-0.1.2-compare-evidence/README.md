# Professional Read · #65

Codex, OpenAI · 2026-12-28 UTC. Branch `codex/visualdata-012-compare` from [#64 / a8005b4](https://github.com/114qq/VisualData/commit/a8005b40091f50fb675502f715a8336826231f8d). Implementation [c7beebf](https://github.com/114qq/VisualData/commit/c7beebf92cb9cc9ca327e569b8fef221560ada9a). Software verification status `executed-with-artifacts`. [File digests](manifest.json). GPT review pending.

## Handoff

The [professional mode suggestion](https://github.com/114qq/VisualData/issues/53#issuecomment-8116934946) applies to the current verified payload, including zero bytes. The `Advanced inspection` Read page can compare a local file and copy the digest even after Save replaces the verification line. Simple mode keeps its existing controls. Both package guides describe the steps with the supplied sample. No research, carrier, encoding, decoding, command line or publication changes.

The comparison opens the chosen file read-only on a worker, checks its length, and reads at most the payload size plus one byte. The first differing byte is numbered from 1. Results refer to the bytes read at that time. A live file may change later. Starting another decode invalidates picker callbacks and outstanding results. A view or language change preserves results for the same payload. No files are uploaded. The clipboard action copies only the full lowercase digest of the recovered bytes and checks the clipboard readback. A match cannot authenticate the source.

Reviewed the shared decode state, desktop card profile, read inspector, language catalog, desktop export configuration, package guides and interchange driver. Both platform CI jobs now exercise the tools. The package consumer performs a second check via the comparison control against the original producer file. The separate audit of the saved file stays in place.

## Observed on Windows

Windows 10 build 19045 x64, Godot 4.6.3 stable official, Python 3.10.11, fixed byte fixtures, no random seeds. All 13 [final source suites](tests) exited 0 with success markers and no engine errors or warnings. The [byte checks](tests/byte_tools-final.txt) exercise real codec recovery, empty data, NUL, invalid UTF-8, BOM and CRLF, one-byte differences at both ends, a large reference, a missing file, cancelled and stale pickers, a superseded worker and locale changes. Clipboard success and failure use a test double. No automated write to the operator's clipboard.

[OpenGL 3.3 execution](screens/gui-third.txt) on a GeForce RTX 2060 checked the rendered controls and footer. [Chinese match](screens/zh-match.png) · [English difference](screens/en-difference.png) · [Japanese difference](screens/ja-difference.png) · 640×480 in [Chinese](screens/zh-small.png), [Japanese](screens/ja-small.png) and [English](screens/en-small.png).

[Production export](package/export.txt) and [test driver](package/driver.txt) succeeded. The local release used the Windows codec from [#64](https://github.com/114qq/VisualData/pull/64#issuecomment-8133660911). With only System32 on PATH the release executable and original product PCK recovered the four cards from the **previous Linux build** `a8005b4`. [Log](package/consume.txt) and [records](package/records.json) include the Windows archive, PCK and codec digests. All four `FILE_COMPARE` checks matched the originals and a separate byte check of the saved outputs agreed. The oversize file was rejected. The same-commit Windows ↔ Linux run belongs on #65 after CI.

## Failures retained

- [Headless](negative/byte_tools-first.txt) and [graphics](negative/gui-first.txt) exposed [clipping at 640×480](negative/en-small-first.png) and [a cleanup warning](negative/gui-first-stderr.txt). The reset timer now belongs to the copy control. The [next check](negative/gui-second.txt) added footer coverage and still caught [clipping](negative/ja-small-second.png) in Japanese and English. Short professional windows now omit redundant headings. The recovery and plaintext notes stay visible.
- [First local export](negative/export-first.txt) failed because the isolated editor profile lacked templates. Retried to a new directory with the installed 4.6.3 templates.
- [First local consumer](negative/consume-first.txt) used just the four published sample pairs. The [fifth row](negative/records-first.json) failed due to the missing oversize input. Kept the same release and restored the original rejected input from the [Linux producer evidence](https://github.com/114qq/VisualData/actions/runs/52190283099/artifacts/18008336570). Rechecked all fixture bytes from that attachment before repeating.

## Reproduction

Use the decoder environment for source tests and an isolated application profile. For each final log use the test name before `-final`. For graphics use the byte tools test with `VDCODE_WORKFLOW_SCREENSHOTS` pointing to an existing empty folder. Set the editor profile back to the installed template directory for export. Use the [interchange layout](../../ci/desktop-interop/README.md) with the original Linux producer files in `incoming` and the archive, its SHA-256 file and driver in `bundle`.

```powershell
& $godot --headless --path godot/VDCodePrompt --quit-after 8500 --script "res://tests/test_$name.gd"
& $godot --rendering-driver opengl3 --quit-after 7000 --path godot/VDCodePrompt --script res://tests/test_byte_tools.gd
pwsh -NoProfile -File packaging/export-godot-windows.ps1 -GodotExe $godot -CodecDirectory $codec -OutputDirectory $release
& $godot --headless --path ci/desktop-interop --script res://pack.gd -- "$bundle/driver.pck"
pwsh -NoProfile -File $checkout/ci/desktop-interop/run.ps1 -Role consume -Commit c7beebf92cb9cc9ca327e569b8fef221560ada9a
```

Logs use LF and replace local directories with placeholders. Next, independently verify stale result handling and check real clipboard transfer on both desktop systems. A blocked filesystem can still delay shutdown while the read worker is joined. No manual desktop certification, physical testing, or independent reproduction claimed.
