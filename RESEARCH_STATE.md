# Research state / 科研接力状态
2026-12-16. P02.6.4.23.9 observed local 48-case diagonal validation complete: nominal31/48, frozen AdaptiveChase46/48, wrong0. See research/P02.6-validation48.md and research/A0/p026-validation48.jsonl. Stage logging fixed in p026_adaptivechase.py; repository version not executed from clean checkout. New seeds60193,61193,62193; failures62193 (11,11),(13,13). Do not tune on validation set. Next task P02.6.4.23.10: independent clean-checkout reproduction, dependency/interface audit, then predeclared full phase sweep with fresh payload and AutoPhase comparator. Historical results remain reported-only unless evidence verified. No physical validation or stable format. Follow AGENTS.md and collaboration/PROTOCOL.md.

## 2026-12-16 repeatability checkpoint
P02.6.4.23.10 local repeatability completed: 48/48 rerun, all non-timing fields match, 31/48 nominal and 46/48 adaptive. See research/P02.6-validation48-audit.md. Evidence status executed-with-artifacts locally, not independently-reproduced. Repository runner research/A0/p026_validate48.py added; clean-checkout execution remains open. Next reviewer should run with OPENBLAS_NUM_THREADS=1 and compare non-timing fields by seed,y,x. Then predeclare fresh full-phase sweep and AutoPhase comparison. No parameter tuning on prior validation cases.

## Checkout checkpoint
Direct clone blocked by DNS (exit128). No new decoder runs. Added requirements-validation.txt and compare_validation.py; see research/P02.6-clean-checkout-plan.md. Next run clean checkout in network-enabled environment, then fresh seed70193 all256 phases with nominal/AutoPhase/AdaptiveChase paired comparison. Proposed, not measured. Do not change frozen parameters.

## Fresh sweep checkpoint
P02.6.4.23.11 seed70193 indices0:16 executed locally, all three methods16/16, wrong0. See research/P02.6-sweep70193.md. Next indices16:256, frozen parameters. Repository runner adapted but not executed from checkout. AutoPhase uses six learned models only. No independent reproduction.

## Canonical roadmap correction / 主路线编号恢复
The original user-approved task numbering is canonical. P02.6.4.23.8 AdaptiveChase optimization is preliminary complete. P02.6.4.23.9 independent payload full-phase validation includes the 48-case pilot, repeatability audit (historical label .23.10), and seed70193 sweep (historical label .23.11, reported 16/256). Preserve historical reports and aliases; do not renumber their files. Next main tasks in order: P02.6.4.24 unknown JPEG channel adaptation; P02.6.5 unified automatic decoder; P02.7 C64; P02.8 C128/C256; P03 physical print/photo. Multi-AI collaboration and reproducibility are cross-cutting infrastructure, not replacement main tasks. Do not add sibling research tasks without owner approval; use subtasks and bounded experiments. Historical numerical claims remain subject to evidence audit. No new experiment in this correction.

## Canonical P02.6.4.23.9 — batch 16:32
Actual local command OPENBLAS_NUM_THREADS=1 python sweep70193.py 16 32, exit 0. 16 cases: nominal12, AutoPhase15, AdaptiveChase16, wrong0. Index30 (1,14) recovered after 49 erasure attempts, no Chase flips. JSONL transcribed from observed output. Cumulative reported 32/256: nominal28, auto31, adaptive32. Next index32. Frozen parameters, known crop/grid, no clean-checkout reproduction. No new sibling task.

## Canonical P02.6.4.23.9 — batch 32:48
Executed local OPENBLAS_NUM_THREADS=1 python sweep70193.py 32 48, exit 0. 16 cases: nominal12, AutoPhase15, AdaptiveChase16, wrong0. Index47 (2,15) recovered with 98 erasure attempts, no Chase flips. JSONL transcribed from actual tool output. Cumulative reported 48/256: nominal40, auto46, adaptive48. Next index48. Frozen parameters, known crop/grid, no clean-checkout reproduction. No new sibling task.

## Canonical P02.6.4.23.9 — batch 48:64
Actual local command OPENBLAS_NUM_THREADS=1 python sweep70193.py 48 64, exit 0. Nominal12/16, AutoPhase13/16, AdaptiveChase15/16, wrong0. Index51 recovered by block fusion, index59 by 49 erasure and 70 Chase attempts; index53 failed after 49 erasure and 546 Chase attempts. JSONL transcribed from observed output. Local cumulative 64 unique records: nominal52, auto59, adaptive63, wrong0, erasures245, chase616. Next index64. Frozen parameters, known crop/grid, no independent checkout reproduction. No new sibling task.

## Canonical P02.6.4.23.9 — batch 64:80
Actual local command OPENBLAS_NUM_THREADS=1 python sweep70193.py 64 80, exit 0. Nominal14/16, AutoPhase16/16, AdaptiveChase16/16, wrong0. Nominal failures indices68 and76. No extra erasures or Chase. JSONL transcribed from observed output. Local cumulative 80 records: nominal66, auto75, adaptive79, wrong0, erasures245, chase616. Next index80. Frozen parameters, known crop/grid, no independent checkout reproduction. No new sibling task.

## Canonical P02.6.4.23.9 — batch 80:128
Actual local OPENBLAS_NUM_THREADS=1 python sweep70193.py 80 128 timed out after 16 complete rows; resumed 96 112 and 112 128, both exit0. 48 unique rows: nominal36, auto40, adaptive47, wrong0, erasures441, chase1848. Index85 failed. Local raw SHA256 f5cb0da2be3506de920df2b75b188757b27d0d0eed11edc3925bc52d6e390d82. Repository JSONL transcribed from actual tool output; serialization may differ. Recounted all local 128 unique rows: nominal102, auto115, adaptive126, wrong0, erasures686, chase2464. Next index128. Frozen parameters, known crop/grid, no independent checkout reproduction. No new sibling task.

## Canonical P02.6.4.23.9 — batch 128:176
Executed local OPENBLAS_NUM_THREADS=1 python -u sweep70193.py 128 176; timed out after 18 complete rows. Resumed 146 162 and 162 176, both exit0. Verified 48 contiguous indices: nominal39, auto48, adaptive48, wrong0, erasures0, chase0. Local raw SHA256 0e03409e40906435d0c218693011d77d6dfede3e8a34cff77470cf1f8b6eacc2. Repository JSONL transcribed from observed execution output; byte serialization may differ. Recounted 176 unique local records: nominal141, auto163, adaptive174, wrong0, erasures686, chase2464. Earlier batches are historical records, not independently rerun in this turn. Next index176. Frozen local runner, known crop/grid, no independent checkout reproduction. No new sibling task.
