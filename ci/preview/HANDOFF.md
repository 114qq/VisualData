# P0 #105 owner preview

The disposable integration uses main → #93 → #98 → #104 in ancestry order, then #102. See `assemble.INPUTS` and the exact run's SOURCES.json. Product scripts, M001 revision 0, both backends and the test vectors stay on those inputs. The #95 and #99 historical evidence sets remain separate.

## Rebuild and check

Use the `ai/codex/105-owner-preview-20261229` pull request against main in 114qq/VisualData. The desktop interchange workflow calls the Web workflow on the PR head, checks both packages and builds the combined preview. Use a full rerun when rebuilding. Other runs and expired artifacts must never be substituted. Keep all source PRs and their bases unchanged.

For the assembly step, check out the same HEAD in a fresh Windows worktree. Install Python 3.11, Chrome, GitHub CLI with read access to Actions, and the requirements below. Set RUN_ID to the successful interchange run. Use fresh output directories. The signature of a new build may differ due to runner, timestamps and dependency versions. Compare the published SHA-256 for the exact downloaded ZIP.

~~~powershell
$source = git rev-parse HEAD
python -m pip install -r requirements-decoder.txt -r web/requirements-test.txt
python -B ci/preview/fetch.py 114qq/VisualData $env:RUN_ID $source inbox
python -B ci/preview/assemble.py inbox owner $source
python -B ci/preview/accept.py inbox owner
~~~

The Actions job fetches only its own run with a read-only token confined to the download step. The final ZIP is published only after acceptance succeeds. Its own outer digest is available from Actions. The extracted folder has SHA256SUMS, exact inputs, per-platform inventories and QA/manifest.json with commands, exit codes, logs and hashes. Use the workflow logs and PR for the separate desktop and browser matrices and failures. Check the acceptance sheet manually.

## Truncated image replies · #105

The Windows #106 and #111 codecs rejected a PNG cut inside IHDR without writing recovered data. OpenCV prepended native diagnostics to the failure stream, so the desktop could not parse its JSON status. This candidate configures the short-lived bridge process before importing OpenCV. The decoder and M001 remain unchanged. The parent process keeps its own logging settings.

See [the local manifest and logs](codec-reply-evidence/manifest.json) for the initial JSON failure, source regression and packaged executable checks. Run `python -B test_codec_bridge.py` and repeat with `--codec-exe` pointing to the downloaded codec. Confirm a truncated file in Read and Inspect yields one error and cannot restore a previous result. Manual UI review is still pending.

## Distribution review

#100 remains open for the two exact inventories. Each package includes the project license and Godot 4.6.3 build-tool license database. Windows also retains the Python license, package notices, and environment versions. See DISTRIBUTION.txt in each package for unresolved attribution, export-template and native dependency checks. Keep Preview status. No physical devices, OS dialog buttons or public distribution have been accepted here.
