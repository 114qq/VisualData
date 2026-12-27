# Interchange handoff · #60

Codex, 2026-12-27 UTC, Windows 10 build 19045, Godot 4.6.3. Branch `codex/visualdata-012-interop` starts at [#61 b2918b5](https://github.com/114qq/VisualData/commit/b2918b555e150fe5508fa0c45c80b0a2c3a058df) after Linux cancellation fixes. Read the package workflows, desktop checks, import and Save paths and the requirements of #60. The [new workflow](../../.github/workflows/visualdata-interop.yml) and [driver](../../ci/desktop-interop) add test infrastructure only. No product, format or packaging changes.

## Observed locally

- Exercised the earlier local Windows ZIP [built from 4fa86f0](../VisualData-0.1.2-create-evidence/archive.txt) in two separate extractions. The [producer](native1-produce.txt) and [consumer](native1-consume.txt) ran the commands in the [runbook](../../ci/desktop-interop/README.md) with exit 0 and no engine errors. The four valid files matched byte for byte and the oversized import invalidated a previous verified result. These are same-platform development checks only.
- The official template ignored the external script probe and [rejected path overrides](smallprobe.txt). The first mounted-pack attempt [reported a missing class cache](secondprobe.txt) even with exit 0. The standalone driver now includes an empty global class list and the workflow checks engine errors and completion markers.
- [Audit controls](audit.txt) used disposable Windows output copies. Corrupting a recovered file and adding an unexpected oversize PNG each failed their row. Omitting the Linux run failed the full check without losing rows. Bash and PowerShell syntax and YAML parsing were also checked. Two local Python environments lacked PyYAML, so the YAML check ran under the installed interpreter with PyYAML 6.0.3.

The [local manifest](manifest.json) covers these logs. The separate cross-OS manifest and report are produced by the Actions audit, with the workflow URL, exact build commit, archive SHA-256 values, saved files and any failed rows. See #60 and its Draft PR for the executed run and reviewer handoff. No physical test or release approval is implied. Independent review pending.
