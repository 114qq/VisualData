# P0 #105 owner preview

The #106 preview uses main → #93 → #98 → #104 in ancestry order, then #102. This combined candidate has #111 as its actual parent. The two subsequent fixes are selective file imports. The source IDs in `assemble.INPUTS` and the owner SOURCES.json document provenance, not additional Git parents.

| Pinned input | Scope |
| --- | --- |
| #106 `8eb563ed7c25863f60308fb816634cf9015d2405` | Unchanged integration base and full-size reference for the Windows comparison |
| #111 `572d440d0386bc757165c4d3333b7e8793007f3f` | Exact packaging filters, packaging controls, same-worker comparison and hosted clipboard driver |
| #114 `e5cb6f949c5e613d8a5f726d449870b12d1900fe` | Local launcher, launcher test, acceptance command, owner instructions and checklist |
| #115 `0f5c24ff0f3b246f5328030d14bc11475573c5f7` | Bridge-only logging configuration and strict truncated PNG regression, including Inspect |

Kept #111's workflows and retargeted the exact head conditions to this branch. The owner acceptance script also runs the bridge tests against the extracted codec. See QA/launcher.log, QA/bridge.log and QA/manifest.json. The full comparison allows the generated launcher bytes to differ. Only the reviewed OpenCV video DLL may be removed. No other dependency filter, M001, product UI, Web runtime or guide template changes.

## Rebuild and check

Use the `ai/codex/105-combined-owner-20261230` pull request against `ai/codex/105-owner-preview-20261229` in 114qq/VisualData. The desktop interchange workflow calls the Web workflow on the PR head, checks both packages and builds the combined preview. Use a full rerun when rebuilding. Other runs and expired artifacts must never be substituted. Keep all source PRs and their bases unchanged.

For the assembly step, check out the same HEAD in a fresh Windows worktree. Install Python 3.11, Chrome, GitHub CLI with read access to Actions, and the requirements below. Set RUN_ID to the successful interchange run. Use fresh output directories. The signature of a new build may differ due to runner, timestamps and dependency versions. Compare the published SHA-256 for the exact downloaded ZIP.

~~~powershell
$source = git rev-parse HEAD
python -m pip install -r requirements-decoder.txt -r web/requirements-test.txt
python -B ci/preview/fetch.py 114qq/VisualData $env:RUN_ID $source inbox
python -B ci/preview/assemble.py inbox owner $source
python -B ci/preview/accept.py inbox owner
~~~

The Actions job fetches only its own run with a read-only token confined to the download step. The final ZIP is published only after acceptance succeeds. Its own outer digest is available from Actions. The extracted folder has SHA256SUMS, exact inputs, per-platform inventories and QA/manifest.json with commands, exit codes, logs and hashes. Use the workflow logs and PR for the separate desktop and browser matrices and failures. Check the acceptance sheet manually.

## Distribution review

#100 remains open for the two exact inventories. Each package includes the project license and Godot 4.6.3 build-tool license database. Windows also retains the Python license, package notices, and environment versions. See DISTRIBUTION.txt in each package for unresolved attribution, export-template and native dependency checks. Keep Preview status. No physical devices, OS dialog buttons or public distribution have been accepted here.
