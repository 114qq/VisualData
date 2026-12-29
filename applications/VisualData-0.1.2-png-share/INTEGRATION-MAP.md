# VisualData 0.1 — P0 Integration Map

**Audit date:** 2026-12-28
**Product candidate:** [PR #73](https://github.com/114qq/VisualData/pull/73), source `fa44ce8316ee954cc0f99f0afa8074fa4bb3e13e`
**Purpose:** Dependency audit and temporary integration plan. This file does not authorize merging, retargeting, rebasing or releasing any existing PR.

## 1. Product dependency chain

The currently published product branch stack is:

| PR | Base branch @ SHA | Head branch @ SHA | Product contribution |
|---:|---|---|---|
| #20 | `main` @ `1d42c5622687d4c8bd54278e5728b47745d3960a` | `ai/chatgpt/p03-application-theory` @ `655266c381702636c99a391cef89f3cd92f30849` | P03 application-layer foundation |
| #28 | `ai/chatgpt/p03-application-theory` @ `7b6b65da75836ee10fa9ba160592f2b557b8af43` | `codex/p035-godot-export` @ `5a6de164470ad7a537fd948f369e4c51a3c29718` | Godot 4.6.3 Windows export and bundled codec |
| #32 | `codex/p035-godot-export` @ `5a6de164470ad7a537fd948f369e4c51a3c29718` | `codex/p0351-utf8-import` @ `716217004c7b9e71828326573db88598eb3b58c7` | UTF-8 BOM/CRLF exact import |
| #37 | `codex/p0351-utf8-import` @ `716217004c7b9e71828326573db88598eb3b58c7` | `codex/p030-decode-error` @ `6fe084cc92a57efcf63bde0469b75de9aa928b29` | Decode failure messaging/state |
| #38 | `codex/p030-decode-error` @ `6fe084cc92a57efcf63bde0469b75de9aa928b29` | `chatgpt/p03-godot-ui-visual-variants-v2` @ `cd11bdd53f7d9eb7d1cc2d5cc7727a4cacfce048` | Professional/Simple Godot UI variants |
| #40 | `chatgpt/p03-godot-ui-visual-variants-v2` @ `cd11bdd53f7d9eb7d1cc2d5cc7727a4cacfce048` | `chatgpt/p03-godot-ui-export-keyboard-fixes` @ `16ad26327df441f7e99aa1510cbd2d18d78f29f8` | Windows export/focus smoke workflow and evidence docs |
| #41 | `chatgpt/p03-godot-ui-export-keyboard-fixes` @ `c39f29073a919c05094c47b20c845645561dd06c` | `codex/p040-focus-parse-fix` @ `2bd187ef2e0b01ce384b5c49b8ee56aefba8a7b3` | Focus traversal export evidence |
| #42 | `codex/p040-focus-parse-fix` @ `2bd187ef2e0b01ce384b5c49b8ee56aefba8a7b3` | `codex/p030-read-image-intake` @ `cd376e07187a2b0fcbec382fa7f4a6aafcb6715c` | Read file intake/drop |
| #43 | `codex/p030-read-image-intake` @ `cd376e07187a2b0fcbec382fa7f4a6aafcb6715c` | `codex/p030-create-card-preview` @ `d143a20bdc9e5c0da3ddea069557557e2b7b8a5f` | Create preview/save/copy |
| #44 | `codex/p030-create-card-preview` @ `d143a20bdc9e5c0da3ddea069557557e2b7b8a5f` | `codex/p030-interface-language` @ `2a49e8a89531ac1e4d8c791ad457f4bb994d2769` | Switchable interface languages |
| #46 | `codex/p030-interface-language` @ `2a49e8a89531ac1e4d8c791ad457f4bb994d2769` | `codex/p030-windows-candidate` @ `4c592094e9037d4f9e03883a762e06512594c814` | Windows packaged candidate |
| #47 | `codex/p030-windows-candidate` @ `4c592094e9037d4f9e03883a762e06512594c814` | `codex/p030-atomic-desktop-save` @ `1d3bb24f63f3cc899d4cac6b16304bbf57540244` | Complete export and overwrite refusal |
| #48 | `codex/p030-atomic-desktop-save` @ `1d3bb24f63f3cc899d4cac6b16304bbf57540244` | `codex/p030-background-decode` @ `3b1e1e850320136625a31694a5baf3d94c0c42ad` | Background decode |
| #50 | `codex/p030-background-decode` @ `3b1e1e850320136625a31694a5baf3d94c0c42ad` | `codex/p03-pro-card-inspector` @ `f4b0e72f34b6f1a5f7d08674665e949dc24b7fe0` | Professional preview pixel inspection |
| #52 | `codex/p03-pro-card-inspector` @ `f4b0e72f34b6f1a5f7d08674665e949dc24b7fe0` | `codex/p03-read-diagnostics` @ `b432eb20d3c21d658c05ad2bd5a5761e5b564ea7` | Read diagnostics and sampling regions |
| #55 | `codex/p03-read-diagnostics` @ `b432eb20d3c21d658c05ad2bd5a5761e5b564ea7` | `codex/visualdata-01-workflow` @ `b16915316da7f58b9713c81491d6cf06e5861d7b` | 0.1 desktop Create/Read workflow |
| #59 | `codex/visualdata-01-workflow` @ `b16915316da7f58b9713c81491d6cf06e5861d7b` | `codex/visualdata-01-linux` @ `a21b8136e38c07f93982c2d4fb540802110006f4` | Linux x86_64 packaging |
| #61 | `codex/visualdata-01-linux` @ `a21b8136e38c07f93982c2d4fb540802110006f4` | `codex/visualdata-012-create` @ `d6c8850ee80decf3e673419cc694c411eeadcfa5` | Cancellable Create and verified preview |
| #62 | `codex/visualdata-012-create` @ `d6c8850ee80decf3e673419cc694c411eeadcfa5` | `codex/visualdata-012-interop` @ `e69eed9e966aa67c9bb22b369cc9874dd6faa1ae` | Windows/Linux ten-row interchange audit |
| #64 | `codex/visualdata-012-interop` @ `e69eed9e966aa67c9bb22b369cc9874dd6faa1ae` | `codex/visualdata-012-save` @ `5ca86d83a726de038dea14753120a67e16e6f1ed` | Background save |
| #66 | `codex/visualdata-012-save` @ `5ca86d83a726de038dea14753120a67e16e6f1ed` | `codex/visualdata-012-compare` @ `66d2b06bcdffbe6589fdb2f448be946f6dbc5c02` | Compare source file and copy recovered SHA-256 |
| #73 | `codex/visualdata-012-compare` @ `66d2b06bcdffbe6589fdb2f448be946f6dbc5c02` | `codex/visualdata-012-copy-product` @ `fa44ce8316ee954cc0f99f0afa8074fa4bb3e13e` | Copy image responsiveness and digital PNG sharing |

PR numbers #45, #49, #51 and #39 are intentionally not inserted into this desktop chain; see section 4.

## 2. Ancestry problems requiring a disposable integration test

### 2.1 #20 current head versus #28's base

- #20 is based on main at `1d42c5622687d4c8bd54278e5728b47745d3960a`, and its current head is `655266c381702636c99a391cef89f3cd92f30849`.
- #28 uses `7b6b65da75836ee10fa9ba160592f2b557b8af43`, an older commit in the #20 branch.
- Compare from `7b6b65d` to current #20 head shows 61 later commits affecting 13 Markdown files and two HTML prototypes; no product code file changes appear in that tail.
- Compare from current main to #20 head reports 158 commits ahead / 6 behind. Current main's tree is identical to the common ancestor tree at `1d42c56`; the six main-only commits are add/revert history with no net tree change.
- Compare from main to `7b6b65d` reports 97 commits ahead / 6 behind and includes the initial P03 application foundation.

**Implication:** the current P0 implementation descends from the earlier `7b6b65d` baseline, not the current #20 head. Do not merge #20's current 61-commit documentation tail into P0 automatically; it includes later roadmap, password and MaxVerify material. Use a temporary candidate to verify the `7b6b65d` base against current main and preserve the owner's P0-only scope.

### 2.2 #40 and #41 are not a clean linear stack

- #40 head is `16ad26327df441f7e99aa1510cbd2d18d78f29f8`.
- #41 declares base SHA `c39f29073a919c05094c47b20c845645561dd06c`, not #40 head.
- Comparing the current base branch `chatgpt/p03-godot-ui-export-keyboard-fixes` to #41 head gives #41 ahead 3 / behind 5, with merge base `c39f290`.
- The five commits after `c39f290` on #40 modify the Windows smoke workflow and P03.1.3 documentation; they do not add runtime product code.
- The final #73 Windows smoke workflow is a newer, more comprehensive workflow. However, the P03.1.3 documentation in #73 remains the older version from `c39f290`.

**Implication:** a temporary integration must either include #40 before #41, or explicitly prove that the newer #73 workflow supersedes the needed workflow changes and decide whether to retain #40's updated documentation. Do not call this stack linear merely because GitHub reports a mergeable state.

## 3. Recommended temporary integration procedure

Do not modify, retarget, rebase, force-push, close or merge any existing PR as part of this procedure.

1. Create a disposable integration branch from current main.
2. Reconstruct the P0 baseline at `7b6b65d`; verify its main ancestry and tree difference.
3. Integrate the product sequence #28 → #32 → #37 → #38 → #40/#41 (resolve the ancestry issue above) → #42 → #43 → #44 → #46 → #47 → #48 → #50 → #52 → #55 → #59 → #61 → #62 → #64 → #66 → #73.
4. At each stage, record merge base, exact source SHA, tree SHA, changed files, conflicts and test outcomes. Do not infer safe integration from `mergeable=true`.
5. Run the complete final-candidate matrix:
   - VDCode Prompt regression.
   - Windows Godot UI smoke.
   - Linux desktop package.
   - Windows/Linux desktop interchange with all ten evidence rows.
6. Rebuild both final packages and publish fresh SHA-256 values. Re-pin and rerun clipboard QA #68 and offline self-check #82 against the final source and package hashes.
7. Keep the final integration candidate separate until the owner completes manual clean-machine GUI/DPI acceptance and explicitly approves a release PR.

## 4. Related PRs that should not be merged into this P0 chain automatically

| PR | Classification | Reason |
|---:|---|---|
| #39 / #45 | Separate native GDScript M001 and Web file-picker experiments | #45 is not a clean descendant of current #39 head: its base is an older snapshot (`48aa759`) of the #39 branch; branch compare shows #45 ahead 4 / behind 17. Both remain outside P0. |
| #49 | Web card inspector | Web-specific; cleanly based on #45 head; not used by the current desktop package. |
| #51 | Web read diagnostics | Web-specific; cleanly based on #49 head; not used by the current desktop package. |
| #23 | Earlier Windows codec packaging QA | Not in the current #55/#59 product chain; rely on the current product package workflows and verify any still-relevant packaging fix separately. |
| #27 | Earlier stale decoded-output state fix | Not an ancestor of the current product stack. Its `test_decode_state.gd` blob SHA `af29a6ebda4d769994d78d858f01c30950867696` appears in #32, but do not merge the old branch wholesale. |
| #68 | Independent clipboard QA | QA-only branch based on #73; re-pin after final package build. |
| #82 | Independent offline package self-check | QA-only branch based on #73; seven-byte smoke, not full acceptance. |
| #84 / #86 | R015 / R016 research | Out of P0 product scope. Keep archived as future research. |

PRs #50 and #52 are in the current stack because later product PRs build on them. Their inspector/diagnostic additions are not the central Create → transfer → Read promise; if removing or reducing them is considered, verify the downstream dependency and retest rather than dropping them by assumption.

## 5. Release gate

A temporary integration candidate is not a release. The P0 release gate remains:

- Original M001 revision 0 unchanged; 0–3313 bytes; 3314 bytes rejected.
- Windows and Linux packages start offline without system Python.
- Original PNG file/attachment transfer is tested in both directions.
- Recovered bytes and SHA-256 match exactly.
- Manual clean-machine GUI, window-size and 100%/125%/150% DPI checks are signed off.
- The owner explicitly approves the final release PR.

**Current assessment:** no existing PR is approved for direct merge. Keep all current PR states unchanged until the disposable integration and owner acceptance are complete.
