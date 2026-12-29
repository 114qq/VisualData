# Offline check of the #93 desktop archives

The [pin](candidate.json) refers to the exact tested packages in [run 52322463901](https://github.com/114qq/VisualData/actions/runs/52322463901). The launchers and mismatch test are from [#82](https://github.com/114qq/VisualData/pull/82). First verify the archive SHA-256 independently. The self-check verifies behavior, not publisher identity.

- Windows x64 – extract the inner ZIP as a folder named `Windows`. Put `Check-VisualData.cmd` next to that folder or inside it, then double-click.
- Linux x86_64 – unpack the inner tar.gz. Put `check-visualdata.sh` next to `VisualData-0.1-linux-x86_64` or inside it, then run `bash check-visualdata.sh`.

The script starts the app headlessly, checks a fixed seven-byte file against its PNG, generates another PNG, saves it and verifies the recovered file. It uses a new temporary folder for every run. Keep the reported path for diagnostics. No separate Python installation is needed for the launcher.

[The CI harness](test_package.py) verifies the pinned archive, runs the launcher twice and deliberately substitutes a different reference file in a private copy. Only that third run must fail. The desktop, real transfer, external media and display scaling still require owner review.
