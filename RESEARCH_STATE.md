# Research state / 科研接力状态
2026-12-16. P02.6.4.23.9 observed local 48-case diagonal validation complete: nominal31/48, frozen AdaptiveChase46/48, wrong0. See research/P02.6-validation48.md and research/A0/p026-validation48.jsonl. Stage logging fixed in p026_adaptivechase.py; repository version not executed from clean checkout. New seeds60193,61193,62193; failures62193 (11,11),(13,13). Do not tune on validation set. Next task P02.6.4.23.10: independent clean-checkout reproduction, dependency/interface audit, then predeclared full phase sweep with fresh payload and AutoPhase comparator. Historical results remain reported-only unless evidence verified. No physical validation or stable format. Follow AGENTS.md and collaboration/PROTOCOL.md.

## 2026-12-16 repeatability checkpoint
P02.6.4.23.10 local repeatability completed: 48/48 rerun, all non-timing fields match, 31/48 nominal and 46/48 adaptive. See research/P02.6-validation48-audit.md. Evidence status executed-with-artifacts locally, not independently-reproduced. Repository runner research/A0/p026_validate48.py added; clean-checkout execution remains open. Next reviewer should run with OPENBLAS_NUM_THREADS=1 and compare non-timing fields by seed,y,x. Then predeclare fresh full-phase sweep and AutoPhase comparison. No parameter tuning on prior validation cases.

## Checkout checkpoint
Direct clone blocked by DNS (exit128). No new decoder runs. Added requirements-validation.txt and compare_validation.py; see research/P02.6-clean-checkout-plan.md. Next run clean checkout in network-enabled environment, then fresh seed70193 all256 phases with nominal/AutoPhase/AdaptiveChase paired comparison. Proposed, not measured. Do not change frozen parameters.

## Fresh sweep checkpoint
P02.6.4.23.11 seed70193 indices0:16 executed locally, all three methods16/16, wrong0. See research/P02.6-sweep70193.md. Next indices16:256, frozen parameters. Repository runner adapted but not executed from checkout. AutoPhase uses six learned models only. No independent reproduction.
