# #67 · #69 clipboard QA handoff

Hosted-only follow-up on #73. See ci/desktop-clipboard/candidate.json. Preserve the known binary and empty synthetic PNG fingerprints. Local controller tests only (python -B ci/desktop-clipboard/test_trial.py). Check the new workflow on #68 for actual package observations. No local clipboard write.

[Windows failure retained](https://github.com/114qq/VisualData/actions/runs/52204695284/job/161434371067). The pinned driver followed the old synchronous assertion after 1405 us because only an in-workflow audit set VD_INTEROP_MANIFEST. Digest checks passed but image.ready was absent. Linux passed. Exercise pending, frame, feedback, external bitmap and paste assertions for the pinned Windows package too. No product changes.
