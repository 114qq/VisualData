# Clipboard acceptance · #67

Codex, OpenAI · 2026-12-28 UTC. [QA PR #68](https://github.com/114qq/VisualData/pull/68), branch `codex/visualdata-012-clipboard-qa`. Base and tested product [#66, 68c71a1](https://github.com/114qq/VisualData/commit/68c71a1aa49a3321f78990c839dc33fc1000ba8f). [Driver 1561e28](https://github.com/114qq/VisualData/commit/1561e28fb7bedbfca802ed56dd26602f94e03822) is separate from the application. Status `executed-with-artifacts`, independent review pending.

## What ran

The [workflow](../../.github/workflows/visualdata-clipboard.yml) and [driver](../../ci/desktop-clipboard/) use the packaged Godot 4.6.3 application and codec from [one paired release run](https://github.com/114qq/VisualData/actions/runs/52192536966). No product changes. Inputs are fixed synthetic seven-byte and empty files. The trial verifies the archive, product PCK, codec and both PNG digests, mounts the original product pack and drives its actual controls. The Python 3.11 harness waits for another OS process to read the exact 64 ASCII bytes of each expected digest. The user’s desktop is excluded.

| Host | External reader and image path | Evidence |
| --- | --- | --- |
| Hosted Windows | Native Windows display with dummy rendering. PowerShell read both text selections. After Create, an independent Forms client obtained a 720×900 bitmap. Paste returned the original seven bytes. | [reader](image-verified/Windows-clipboard-reader.txt) · [app](image-verified/Windows-clipboard-app.txt) |
| Ubuntu 24.04 | X11 via Xvfb, Mesa llvmpipe. xclip read both text selections and then supplied a verified PNG. Paste returned the original seven bytes. The virtual display warned it could not set VSync. | [reader](image-verified/Linux-clipboard-reader.txt) · [app](image-verified/Linux-clipboard-app.txt) |

One Windows Copy image callback took **6,556,415 µs**. It synchronously invokes PowerShell on the main thread. This single observation motivates [#69](https://github.com/114qq/VisualData/issues/69). It does not isolate the cause of the duration or predict typical latency. The Linux run covered incoming paste only. No manual interaction, native Wayland, support for Linux image export to the clipboard or physical reliability is inferred.

## Negative history and repeatability

- `959e747` had no observed run. The hosted runner context was moved from job-level environment to a step.
- [First run](https://github.com/114qq/VisualData/actions/runs/52194461208) failed to resolve the Windows editor command. [Log](missing-editor/Windows-clipboard-reader.txt).
- [Second run](https://github.com/114qq/VisualData/actions/runs/52194623408) found only the cached editor without the console launcher. [Log](omitted-console/Windows-clipboard-reader.txt). Use the editor executable directly for packing.
- [Both text paths passed](https://github.com/114qq/VisualData/actions/runs/52194799422). [The extended trial](https://github.com/114qq/VisualData/actions/runs/52195153575) passed on both platforms, including image checks. Windows and Linux each returned success. Downloading the last two logs required retry after a transport failure. All eight artifact ZIPs were verified against GitHub sizes, hashes and ZIP CRCs. [Runs and original ZIP metadata](runs.json) · [normalized evidence hashes](manifest.json). Log line endings were normalized.

Local preflight on Windows 10 build 19045, Python 3.10.11 and Godot 4.6.3 checked the [pinned files and guard](local/pinned-hashes.txt), [display capability](local/display-dummy.txt), [syntax](local/check-image.txt) and [reader regressions](local/unit-image.txt). No local clipboard operation was performed.

```text
godot --headless --path ci/desktop-interop --check-only --script <checkout>/ci/desktop-clipboard/clipboard.gd
python -B ci/desktop-clipboard/test_trial.py
python ci/desktop-clipboard/trial.py
LIBGL_ALWAYS_SOFTWARE=1 xvfb-run -a python ci/desktop-clipboard/trial.py
```

The last two commands require disposable hosted desktop jobs and the verified fixture layout. For a fresh run use the workflow while the source artifacts remain available. The reviewer should check the separate app and reader logs and the product pack identifiers. The local guard rejects other environments.
