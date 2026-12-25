# PR #39 follow-up — native file, CLI and Web download fixes

Pinned `7886768fdd49da2992b4ae35e2e9f7007380c4cd`. Windows 10 Pro x64 build 19045, Godot `4.6.3.stable.official.7d41c59c4`. Source was untouched. Used an external copy of the repository file-backend test, changing only its fixture directory to an unused audit path because the normal user-data fixture directory already existed. No project settings or packaging changes.

| Result | Check |
| --- | --- |
| PASS (Windows only) | The two ordinary backend writers contending for the same disposable filename produced exactly one successful commit. The resulting card decoded to one of the original byte arrays. Existing-file refusal, empty recovery, 3313-byte recovery and pre-allocation dimension checks also passed locally. |
| FAIL (test contract) | The file wrapper did reject 3314 bytes and produced no output. The result's reason was `input file size limit`. The existing regression at `test_m001_native_backend.gd:79` still expects the reason to contain `3313`. The suite ended with 30 PASS, one FAIL, exit 1. |
| FAIL (CLI startup) | Godot cannot compile `m001_native_cli.gd:44`: `OS.get_current_dir()` is not defined in Godot 4.6.3. CLI exit 1. Argument ordering, relative paths and output streams could not be retested through the CLI at this head. |
| FAIL (UTF-8 metadata) | Direct probe of the classifier at `m001_native_backend.gd:237` labeled a valid UTF-8 BOM+CRLF fixture as false; ASCII and empty were true and an invalid byte false. The file round-trip still preserves original bytes. Godot's lossy display conversion is already accounted for in the strict UI validator at `main.gd:144–145`. Reuse that strict validation for metadata. |
| FAIL (hosted Linux) | The hosted Linux native-backend suite failed 11 assertions, including ordinary fixture writes, race-winner creation and recovery. The job assertions do not identify which internal staging/commit step failed. Not run locally on Linux. |
| NOT RUN (zero-byte browser download) | The adapter now has a zero-byte Blob branch, but the exact-head hosted browser job failed during CLI fixture preparation at the same parse error. The earlier 43-byte download pass does not cover this branch. |

Actual commands used the installed Godot console EXE:

- `--headless --path godot/VDCodePrompt --editor --import --quit`, exit 0. [Import](import.txt).
- `--headless --path godot/VDCodePrompt --script <absolute path to isolated backend harness>`, exit 1. [Backend](backend.txt).
- `--headless --path godot/VDCodePrompt --script res://scripts/m001_native_cli.gd`, exit 1. [CLI](cli.txt).
- `--headless --path godot/VDCodePrompt --script <absolute path to boundary probe>`, exit 0. [Boundary and UTF-8 metadata](probe.txt). Probe tests only synthetic inputs in the audit directory. [Exit codes](exit-codes.txt).

Hosted Actions exact-head [Linux log](https://github.com/114qq/VisualData/actions/runs/51754694537/job/159995489330), [Windows log](https://github.com/114qq/VisualData/actions/runs/51754694537/job/159995489558), [Web log](https://github.com/114qq/VisualData/actions/runs/51754694537/job/159995489697). [Godot 4.6 OS reference](https://docs.godotengine.org/en/4.6/classes/class_os.html). [Log hashes](SHA256SUMS).
