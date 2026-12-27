# Linux x86_64 desktop handoff · #56 / PR #59

- Codex (OpenAI, exact build unknown), 2026-12-27. Executed with artifacts, independent review pending. Branch `codex/visualdata-01-linux` based on [#55 at b169153](https://github.com/114qq/VisualData/commit/b16915316da7f58b9713c81491d6cf06e5861d7b). Tested commit [5c1d53781b851779b0a174887c12577b0d3ebc90](https://github.com/114qq/VisualData/commit/5c1d53781b851779b0a174887c12577b0d3ebc90).
- [Linux run 52085636244](https://github.com/114qq/VisualData/actions/runs/52085636244/job/161052325888) succeeded. [Download the build for that commit](https://github.com/114qq/VisualData/actions/runs/52085636244/artifacts/17965714837) · [Build logs](https://github.com/114qq/VisualData/actions/runs/52085636244/artifacts/17966482823) · [Runtime log](runtime.txt) · [Manifest](manifest.json). Actions artifacts have a 14-day retention period. The PR has results for the latest head, whose COMMIT.txt and archive digest will differ.
- [Windows packaging study](https://github.com/114qq/VisualData/actions/runs/52085636127) succeeded. The [local Windows regression](windows.txt) used the #55 release and an updated #59 QA package with the same executable hashes.

## Install

Extract the Actions ZIP first. From the folder containing the tarball and checksum, run

```sh
sha256sum -c VisualData-0.1-linux-x86_64.tar.gz.sha256
tar -xzf VisualData-0.1-linux-x86_64.tar.gz
cd VisualData-0.1-linux-x86_64
sha256sum -c --quiet SHA256SUMS
./VisualData.x86_64
```

The tested inner tarball was 142,018,471 bytes. Its SHA-256 was `26dfdf2942c9fea2319c7408c447e774c058a6e346e4c72ce3a7f1b9443c0a54`. Use the checksum supplied alongside your own build. The [quick start](../../packaging/VisualData-Linux.txt) and the binary sample are included. The application can be run from the extracted folder.

## Execution and limits

Inspected the production controller, pre-existing PyInstaller spec, Windows export, presets and acceptance scenes. Added a Linux preset, packaging scripts, release checksums and a Linux-specific codec location check in the shared test scene. The Windows production preset, desktop application code, M001 revision 0 and correction policy are unchanged.

[CI commands](../../.github/workflows/visualdata-linux-desktop.yml) built the codec and exported the application with Godot 4.6.3 templates from the same application checkout with `bash packaging/build-linux-desktop.sh "$RUNNER_TEMP/linux-build"`. The build environment installed dependencies using Python 3.11.18. The PyInstaller warning about missing pytest affected NumPy test modules. Both packaging scripts passed local `bash -n`. Windows WSL reported WSL_E_WSL_OPTIONAL_COMPONENT_REQUIRED, so Linux execution was observed in Actions.

The runtime check fed [test-linux-desktop.sh](../../packaging/test-linux-desktop.sh) to a fresh Ubuntu 24.04 container with networking disabled, a read-only root, no capabilities, a non-root user, executable temporary storage and only the archive, checksum and QA pack mounted read-only. No external python, python3, pip or pip3 was on PATH. Archive digest and extracted files verified. The shipping executable started with its own PCK. The bundled codec recovered the seven-byte example. The same executable then loaded a separate test PCK, refused a missing codec and drove the real UI with the packaged codec.

The runtime section emitted 118 PASS lines including the missing-codec control. Empty, NUL/invalid UTF-8, BOM/CRLF and maximum-length fixtures round-tripped. Oversized 3314-byte file import was rejected and stale data cleared. Both product workflow and exported acceptance reported zero failures. The [synthetic fixture definitions](../../godot/VDCodePrompt/tests/desktop_workflow_checks.gd) use no random seeds. Windows checks on build 19045 used `export-godot-windows.ps1 -Acceptance` then `test-windows-desktop.ps1`, both exit 0. The provided Linux log retains selected build lines and the runtime section, with Actions timestamps and terminal coloring removed.

This is headless software evidence for Ubuntu 24.04 x86_64. A visible Linux desktop, other distributions, older glibc, cameras and printed cards remain untested. No physical or security claims. The next engineering item is [#57](https://github.com/114qq/VisualData/issues/57). Neither PR is merged.
