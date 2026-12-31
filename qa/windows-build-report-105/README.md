# #105 · Windows ZIP verification and size reporting

[Claim](https://github.com/114qq/VisualData/issues/105#issuecomment-8254592803) · [Pinned #136](https://github.com/114qq/VisualData/commit/c179436d2e2780a3a51693b78fa0733dac9b7da4) · [Commands, statuses and hashes](manifest.json)

## Decision for GPT

Put each ZIP's measurements in the Windows packaging study [job summary](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands#adding-a-job-summary). Check the inventories before uploading. The [workflow](../../.github/workflows/vdcode-windows-codec.yml) still builds two standalone tools and three archives. A single Actions download bundles all three ZIPs and the build records, so its byte count double-counts both tools. Keep the owner preview and delivery process unchanged.

[Measured locally](evidence/report-03.txt) on Windows 10 x64 using CPython 3.10.11, PyInstaller 6.22.3, PowerShell 7.7.0 and Compress-Archive 1.2.7. The hosted workflow uses Python 3.11. These figures belong to the local run only.

| Archive | ZIP bytes | Logical unpacked bytes | Files |
| --- | ---: | ---: | ---: |
| Standalone codec | 63,778,698 | 168,971,669 | 1,273 |
| Python desktop | 84,221,914 | 218,176,121 | 2,199 |
| Both standalone tools | 148,000,590 | 387,147,790 | 3,472 |

The tools have 1,271 matching relative paths with identical lengths and digests. Each copy accounts for 163,015,711 uncompressed bytes and [58,375,494 compressed member bytes](evidence/recheck-02.txt) in the combined archive, excluding ZIP overhead. This measures duplicate data. Measuring any actual saving would require a different build. The [separate #116 Windows inventory check](evidence/owner-scope-01.txt) found Godot and the codec without the Python desktop executable. The above duplication does not apply to that preview. No library was removed.

## Defect and negative controls

On the pinned workflow, a disposable Windows sample held a nine-byte executable fixture and a 14-byte hidden file. Neither the ZIP nor the original file list included the hidden file. The [build still succeeded](evidence/hidden-baseline-01.txt). An [independent disk listing](evidence/inventory-baseline-01.txt) caught the omission. Neither real build directory contained a hidden file.

- Inventory with `Get-ChildItem -Force` includes both files. The same compression step [listed 23 bytes](evidence/hidden-inventory-02.txt) in the inventory and omitted the hidden member from the ZIP. The [new check](evidence/hidden-reject-03.txt) failed before upload and wrote [no success summary](evidence/workflow-03.txt). Hidden files are never added automatically.
- The checker reads each [ZIP member](https://docs.python.org/3.11/library/zipfile.html#zipfile.ZipFile.open) in chunks without extraction. It validates source SHA, exact archive set, archive bytes and hashes, per-file paths, sizes and hashes, and unpacked totals. Only an accepted report gets appended. This is an internal consistency check against the same build's inventory.
- [Ten tests](evidence/unit-03.txt) exercise the report and negative controls including a recomputed ZIP hash after an equal-length content change, repeated paths, missing files and a wrong commit. An earlier duplicate-name warning from the deliberate fixture is retained. The final test explicitly expects that warning and runs with other warnings treated as errors.

## Replay and limits

Follow [the package instructions](../../packaging/README.md). To repeat the hidden control in a disposable workspace, build minimal folders with one file in each tool, then create `dist/vdcode-codec/extra.dat` and set its Windows Hidden attribute. Run the archive step, then the verification step. Expect a missing-file error and no summary. All fixture files are synthetic. Do not run this control in a real installation.

For a paired run, build both tools once in a clean pinned checkout. Use the original and revised PowerShell archive steps in separate directories on copies of the same outputs. The local study used the pinned product SHA in both manifests. Pass both dist paths and that SHA to [compare.py](compare.py). This script verifies all six archives again. [Original](evidence/archive-build-01.txt) and [candidate](evidence/archive-build-02.txt) have the same per-file inventories, member order and sizes. ZIP hashes differ. Directory timestamps changed in 4, 5 and 9 entries respectively. The runs do not establish byte-reproducible ZIPs.

[Plugin selection](evidence/bundle-01.txt), [packaged codec](evidence/codec-01.txt) and [bridge](evidence/bridge-01.txt) passed. Both PyInstaller logs retain the missing pytest warning for NumPy's test subpackage. A [local YAML audit](evidence/workflow-02.txt) ran with the packaging interpreter lacking PyYAML. Repeating with the audit interpreter [passed](evidence/workflow-03.txt). The shipped tools and workflow require no new dependency.

[Capture fingerprints](evidence/origin.json) cover raw combined logs with exit markers. Published captures normalize local paths and line endings. Build logs retain only versions, warnings, errors, codec selection, completion and exits. No installer, clean-PC, GUI, storage allocation, performance or physical test claims. Next reviewer should check hosted measurements and trigger the missing-file control on an isolated Windows directory.
