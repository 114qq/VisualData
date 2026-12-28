# Windows ↔ Linux desktop package check · #60

Run [the workflow](../../.github/workflows/visualdata-interop.yml) on a single pinned commit. Both producers run the existing release build scripts. Each consumer uses its own platform's archive from that run and the opposite runner's cards. Only the build and final independent file audit use Python. No application source, installed interpreter or editor is required by the extracted runtime.

The test starts the normal executable with its shipping PCK first. In that temporary extraction only, the original pack is renamed to `Product.pck`. The [driver pack](pack.gd) has a minimal test entry point, an empty class cache and no product scenes or scripts. It checks the product scene is absent, mounts the release PCK and drives the real Godot Create, preview Save PNG, Read and Save controls. A separate audit verifies the mounted pack and sidecar hashes against the downloaded archives. No test driver goes into a release.

For each saved file the consumer opens Advanced inspection and compares the recovered payload with the producer's original file. It requires a match, checks that the selected file stayed intact and records `FILE_COMPARE` in the consumer log. The separate audit still compares the actual saved file. This check leaves the system clipboard untouched.

| Input | Expected outcome |
| --- | --- |
| Empty | A real zero-length saved file |
| Binary | Seven bytes including NUL and invalid UTF-8 |
| BOM and mixed newlines | 34 exact bytes including CRLF and LF |
| Maximum | All 3313 bytes, byte i equals i modulo 256 |
| Maximum plus NUL | Reject 3314 bytes. No card, retained result, save dialog or new Create job after a prior verified maximum. |

Linux runs in an Ubuntu 24.04 container with networking disabled, the bundle and incoming cards mounted read-only and a writable scratch space. Windows uses fresh APPDATA and System32-only PATH. The Windows host is not air-gapped. Both run a release executable with its installation-relative bundled codec.

## Run and inspect

The producer runner needs Godot 4.6.3 with templates, Python 3.11, PyInstaller 6 and `requirements-decoder.txt`. See the workflow for exact platform build commands. From a workspace containing `bundle`, execute the following in separate work directories for each role. The consumer also needs the opposite platform's producer results under `incoming`. The directories must be fresh because the application refuses to overwrite outputs.

```powershell
pwsh -NoProfile -File ci/desktop-interop/run.ps1 -Role produce -Commit $sha
pwsh -NoProfile -File ci/desktop-interop/run.ps1 -Role consume -Commit $sha
```

Download and extract all Actions artifacts to subdirectories named after each artifact under `evidence`. Recheck them outside the application with

```sh
python3 ci/desktop-interop/audit.py evidence report "$SOURCE_SHA" "$RUN_URL"
```

The audit hashes both inner archives, checks that both roles used the same revision, pack and codec for their platform, compares every source and recovered file against deterministic fixtures, and preserves ten matrix positions even for missing evidence. A rejected input has no recovered hash. No PNG-to-PNG equality is required. The workflow publishes `exchange-report` with the Markdown table and JSON manifest. Record the run link and retained failures on #60 and its PR. Repeat at the reviewed release revision if the product or packaging changes.
