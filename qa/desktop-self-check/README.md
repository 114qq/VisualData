# #53 · Offline PNG check / 离线 PNG 自检

Standalone QA companion for [the #73 product at fa44ce8316ee954cc0f99f0afa8074fa4bb3e13e](https://github.com/114qq/VisualData/commit/fa44ce8316ee954cc0f99f0afa8074fa4bb3e13e). It does not alter the archive, the application, the M001 carrier or the default mode. Use only the trusted, complete package with its original sample pair.

## Run it

- **Windows** · Put [Check-VisualData.cmd](Check-VisualData.cmd) next to VDCodePrompt.exe, or beside a Windows folder containing that executable. Double-click the script. It pauses at the result. Set VISUALDATA_CHECK_BATCH=1 only for unattended runs.
- **Ubuntu 24.04 x86-64** · Put [check-visualdata.sh](check-visualdata.sh) beside VisualData.x86_64 or next to the extracted VisualData-0.1-linux-x86_64 folder. From that directory run `bash check-visualdata.sh`. Use LF line endings.

Windows 用户将脚本放在程序旁边，或放在包含 Windows 子目录的上一级，再双击。Linux 用户解压原包后，在同级目录执行上述 Bash 命令。看到 PASS 且退出码为 0 才表示该次自检通过。FAIL 会显示出错阶段。请保留原包及样例。

The launcher starts the production desktop headlessly, checks the supplied seven-byte PNG against its binary reference, and runs the packaged codec through encode, save-png, decode and save-bytes. It compares both the saved PNG and recovered file byte for byte. No installed Python, editor, clipboard access, account or network service is needed for these two launchers. Each run retains synthetic diagnostics and output under a new temporary folder printed at startup. A missing package, invalid sample, mismatched bytes or failed command must yield a nonzero exit. No arbitrary user file arguments are accepted.

This checks a functional path using the supplied sample. It cannot establish package authenticity, screen layout, arbitrary file support, cloud transport, physical recovery or human acceptance. Use the [separate cross-platform audit](https://github.com/114qq/VisualData/actions/runs/52238526536) for empty, BOM, capacity and cross-package evidence.

## Verification handoff

Pin the exact parent SHA, [artifact run and inner package digests](candidate.json) together. Re-pin after a product change. The PR-only [runner](../../.github/workflows/visualdata-package-check.yml) gets the package through GitHub Actions and runs [test_package.py](test_package.py). This separate harness needs Python. It verifies the archive before extraction, starts the launcher twice, independently checks output bytes and result isolation, then alters **only a temporary reference** to seven different bytes. The supplied PNG must then fail the reference comparison. A negative test includes one expected FAIL message with exit 1.

Local Windows x64, CPython 3.10.11, Godot 4.6.3 packaged runtime. With RUNNER_TEMP pointing at a fresh test parent and PRODUCT_SHA set to the pinned revision, ran `python -B qa/desktop-self-check/test_package.py <folder-containing-release-archive>`. See [Windows log](evidence/windows.txt), [additional Windows runtime check](evidence/runtime.txt), [archive checks](evidence/archive-check.txt), [recheck of the 10 actual producer and consumer rows](evidence/payload-recheck.txt) and [evidence manifest](evidence/manifest.json). Local checks executed on Windows only. Use the PR jobs for independent OS runs. No check here authorizes merging or deployment.
