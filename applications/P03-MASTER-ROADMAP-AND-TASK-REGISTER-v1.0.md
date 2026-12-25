# P03 — VDCode master roadmap and task register v1.0

**Owner-approved strategic direction (2026-12-22):** develop the full application family over time, with commercializable applications prioritized. ChatGPT leads research, product planning, routine implementation/review and GitHub coordination. Codex is a selective engineering specialist for local Windows/Godot operations, difficult debugging and independent review. GitHub is the durable source of truth.

**Status vocabulary:** DONE = evidence exists for the stated scope; IN REVIEW = implementation/evidence exists but PR is not integrated; ACTIVE = currently authorized next task; PLANNED = not started; BLOCKED = dependency or unresolved decision. A successful CI run is not proof of a physical-channel claim or full product release.

## 1. Product and research destination

VDCode is intended to grow beyond one encoding demo into a family of products:
1. Prompt / AI-workflow sharing cards.
2. Encrypted prompt, conversation-export, image and file payloads.
3. Multi-card / multi-image offline file transfer and reassembly.
4. Creator tools, templates, batch generation, collections and team workflows.
5. Offline archives and developer/enterprise integration.

Commercialization is the ordering principle, not a license to skip reliability or security gates. The first product should validate user value quickly; later security and file-transfer products require their own threat models and acceptance evidence.

## 2. Phase roadmap

### P03.0 — Application theory, users and commercial opportunity
**Status: IN REVIEW / theory draft exists.**
- [x] Draft layered application theory: application object, optional security, container, data processing, visual mapping, channel.
- [x] Record long-term strategy: all application families, commercial priority.
- [ ] Define target users and jobs-to-be-done for prompt creators, AI users, privacy-oriented users, offline-transfer users and archive/enterprise users.
- [ ] Compare alternatives: QR / structured-append QR, links/cloud drives, encrypted archives and secure-share products.
- [ ] Validate pain points and willingness-to-pay using interviews or low-cost prototypes.
- [ ] Freeze no protocol or cryptographic design at this phase.
**Exit evidence:** opportunity matrix, user evidence, risks, MVP choice and explicit non-goals.
**Reference:** `applications/P03-application-theory-v0.1.md`; parent PR #20.

### P03.1 — Prompt / AI-workflow card MVP
**Status: PLANNED / prototype foundations exist.**
**UI/UX brief:** [P03.1 Desktop UI/UX Redesign Brief v0.1](P03.1-DESKTOP-UI-UX-REDESIGN-BRIEF-v0.1.md). Visual redesign is queued after P03.5.1 and integrated runtime acceptance; current UI remains a functional prototype.
**Detailed PRD:** [P03.1 Prompt Sharing MVP PRD v0.1](P03.1-PROMPT-SHARING-MVP-PRD-v0.1.md).
- [ ] Define versioned application envelope for prompt text, title, description, variables/examples and optional attribution/license.
- [ ] Preserve exact original bytes and explicit text encoding; establish safe preview/copy behavior.
- [ ] Never auto-execute decoded prompts, URLs, tools or code.
- [ ] Test actual payload capacity and refusal boundaries using current M001; no wire-format changes without owner approval.
- [ ] Implement create → export image → scan/import → preview → exact recover → copy/save.
- [ ] Compare task completion time and first-use friction against QR and ordinary links.
**Exit evidence:** reproducible test vectors, usable local prototype, user task results, limitations and no-execution safety checks.

### P03.2 — Desktop client and core UX
**Status: IN REVIEW.**
- [x] Establish Python/Tkinter reference client and Godot primary UI candidate.
- [x] Share the existing codec implementation; do not reimplement M001 in GDScript.
- [x] Add stale-output invalidation and generation-bound save behavior in PR #27.
- [ ] Review and reconcile PR #27 against the latest parent branch; verify no regression.
- [ ] Complete strict UTF-8/BOM/CRLF import behavior (Issue #29).
- [ ] Test error, cancel, empty, binary, overwrite and stale asynchronous callback states.
**Exit evidence:** reviewed integrated code, passing CI and Godot 4.6.3 GUI/source regressions.

### P03.3 — Dependency-isolated packaging architecture
**Status: IMPLEMENTED / IN REVIEW.**
- [x] Windows one-folder codec and Python/Tkinter packaging specs.
- [x] Godot exported runtime uses sibling codec and does not rely on system Python/PATH.
- [x] Document separate editor/development fallback and exported runtime behavior.
- [ ] Pin dependencies/toolchains and improve reproducible builds.
- [ ] Add release metadata, license notices, signing/AV review and installation/uninstall UX.
**Exit evidence:** reproducible artifacts with complete manifests and no undeclared system runtime dependencies.
**Reference:** `applications/P03.3-dual-desktop-client-strategy-v0.1.md`.

### P03.4 — Windows package measurements and standalone Python client
**Status: DONE for measured local Windows scope; PR #23 evidence is separate and not merged.**
- [x] Windows x64 PyInstaller one-folder codec and Tkinter builds.
- [x] Local Windows 10 evidence for packaged byte-exact round trips, paths with spaces/non-ASCII, restricted PATH and overwrite/oversize refusal.
- [x] Record EXE/folder/ZIP sizes and per-file SHA-256.
- [x] Hosted Windows CI and artifact evidence.
- [ ] Reconcile Codex PR #23 evidence changes into the canonical parent only after review; PR #23 diverged and must not be merged blindly.
**Known measurements:** codec ZIP 78,864,644 bytes; Python/Tkinter ZIP 82,016,537 bytes; combined ZIP 160,881,159 bytes. These are local Windows measurements from the documented build, not Godot installer size.
**Reference:** `applications/P03.4-desktop-package-size-study-v0.1.md`, PR #23.

### P03.5 — Godot Windows exported runtime
**Status: IMPLEMENTED; PR #32 technical review complete, GitHub Actions #85 PASS (2/2 jobs), ready for owner/maintainer approval and stacked integration. Not merged; not a release approval.**
- [x] Godot 4.6.3 stable Windows x64 official export templates.
- [x] Reproducible export preset and PowerShell build/assembly script.
- [x] Actual EXE + PCK + sibling codec export and Windows launch.
- [x] Headless and non-headless OpenGL launch exit 0.
- [x] QA exported runtime codec byte-fidelity 6/6, Unicode/spaced path and PATH isolation.
- [x] Missing codec gives repair/reinstall guidance without Python fallback.
- [x] Record full distribution size 314,999,462 bytes and ZIP 115,024,696 bytes, with SHA-256 manifest.
- [x] Codex submitted strict UTF-8/BOM/CRLF source fix and regression suite in PR #32; original 12-failure log preserved and source regression 16/16 PASS locally.
- [x] Fresh exported production Windows UI imported the original 26-byte BOM+CRLF fixture, generated, decoded and saved byte-identically; source/recovered SHA-256 `926acc6d287c2446e525ad56516e1e5ba2c700f4669c813f5e3f79858806dbd0`.
- [x] Corrected PR #32 CI trigger in CI-only commit `716217004c7b9e71828326573db88598eb3b58c7`; owner-only guards added to Linux and Windows jobs.
- [x] GitHub Actions run #85 PASS (2/2): Linux compile, decoder, prompt/BOM, codec bridge, capacity; Windows Tkinter state 5/5.
- [x] ChatGPT independent source/evidence review completed; PR #32 marked ready for review and received a COMMENT review. GitHub rejected self-approval because connected identity 114qq is also PR author; independent owner/maintainer approval remains pending.
- [x] PR #27 stale-output code reviewed and carried into PR #32 as cherry-pick `312a4cd7cb700941536235da725f269fd54eda48`; retain PR #27's separate red/green evidence during integration.
- [x] PR #28 export/runtime evidence reviewed; PR #32 is stacked directly on PR #28 head. Old pre-fix production UI export is not release-acceptable on its own.
- [ ] Reconcile PR #27/#28/#32 onto current PR #20 head without blind merge/cherry-pick; preserve evidence and rerun fresh integrated export.
**Limitations:** production GUI edited-import roundtrip, offline, clean VM and physical channel NOT RUN. Godot GDScript suites are local Godot 4.6.3 evidence, not GitHub Actions coverage. No release acceptance until owner/maintainer approval, stacked integration and fresh integrated export.
**Reference:** PR #28, PR #32 and their evidence reports.

### P03.6 — Security and encrypted payload
**Status: DESIGN DRAFT COMPLETE / NOT IMPLEMENTED; focused independent review queued as Issue #35.**
- [x] Draft threat model, mode separation and fail-closed requirements in `applications/P03.6-PASSWORD-PROTECTED-PROMPT-DESIGN-v0.1.md`.
- [x] Define safe meaning of user-selectable/imported encryption methods: declarative profile data selecting allowlisted built-in implementations only; arbitrary uploaded code is out of scope.
- [x] Record candidate KDF/AEAD families, envelope/AAD requirements, password handling, capacity implications and negative-test gates.
- [ ] Owner confirms profile-import interpretation and the simple/advanced profile UX.
- [ ] Select and pin one maintained crypto library shared by Python/Tkinter and Godot; verify platform support and licenses.
- [ ] Select one reviewed suite/profile and benchmark bounded KDF parameters on minimum supported hardware.
- [ ] Complete focused independent security/design review (Issue #35) before implementation.
- [ ] Implement a small password-protected single-card prompt prototype only after design approval.
- [ ] Complete cross-client vectors, fail-closed negative tests, secret-handling review and independent implementation review before security claims.
**Exit evidence:** reviewed design, interoperable vectors, negative tests, resource limits, key-loss behavior and independent review. No claim of secure chat merely because an image carries ciphertext.

### P03.7 — Multi-card and general file/image transfer
**Status: PLANNED.**
- [ ] Versioned fragment manifest: object ID, index/count, total length, per-fragment integrity and format version.
- [ ] Test missing, duplicate, reordered, mixed-object, corrupt and replayed fragments.
- [ ] Bound memory, pixels, fragment count, decompression ratio and processing time.
- [ ] Compare same-area/same-condition tiled QR and ordinary file transfer baselines.
- [ ] Only propose new visual coding/wire format if M001 capacity/robustness is demonstrated insufficient; require owner approval.
**Exit evidence:** interoperable vectors, reassembly reliability and matched comparative experiment.

### P03.8 — Creator workflow and commercialization validation
**Status: PLANNED; strategic priority after first stable Prompt MVP.**
- [ ] Validate templates, collections, version history, batch generation, branded exports and team sharing with real creators.
- [ ] Test free local use before adding account/cloud complexity.
- [ ] Prototype pricing/paid tiers and measure actual willingness-to-pay; do not assume subscription or pricing.
- [ ] Assess support cost, acquisition channels, privacy defaults and retention.
- [ ] Select a narrow paid feature only after evidence of recurring user value.
**Exit evidence:** documented user interviews/behavior, repeated usage and credible payment evidence.

### P03.9 — Offline archives, developer and enterprise products
**Status: PLANNED / long-term.**
- [ ] Long-term format/version compatibility and archive readability.
- [ ] Batch/SDK/CLI and auditable workflows.
- [ ] Device provisioning only after security review; do not encode live credentials by default.
- [ ] Enterprise requirements, compliance and support model.
**Exit evidence:** real deployment partner/user evidence, supportable compatibility and retention policy.

### Cross-cutting P03.10 — Physical channel and reliability research
**Status: PLANNED; software CI does not satisfy it.**
- [ ] Preregister print/display/camera conditions and source payloads.
- [ ] Measure exact recovery, rejection and wrong-output rates separately.
- [ ] Compare QR baselines at matched total area and conditions.
- [ ] Test print aging, camera/device variation, compression/cropping and multi-card assembly.
**Exit evidence:** raw physical data, provenance, reproducible analysis and independent review. No synthetic fixture may be described as physical evidence.

## 3. Current task queue (ordered; one active Codex task at a time)

| Order | Task | Owner | Status | Depends on |
|---|---|---|---|---|
| 1 | Issue #31 — Windows desktop UI visual baseline audit | Codex | EVIDENCE DELIVERED / PARTIAL; independent review posted; one FAIL + three NOT RUN; targeted follow-up requested | reviewed PR #32 head; fresh production build |
| 2 | PR #32 / Issue #29 — UTF-8 BOM/CRLF fix | ChatGPT + owner/maintainer | TECHNICAL REVIEW PASS; awaiting independent approval and integration | PR #28 |
| 3 | Reconcile PR #27/#28/#32 onto current PR #20 head; preserve all evidence | ChatGPT | PLANNED after PR #32 approval | #31 baseline and owner approval |
| 4 | Issue #33 — integrated Windows clean-machine/offline acceptance | Codex | QUEUED / NOT AUTHORIZED; do not claim | #31 reviewed; #32 integrated; exact commit + owner authorization |
| 5 | Issue #30 — Prompt desktop UI/UX redesign | ChatGPT | QUEUED after baseline and integration | #31 evidence; integrated code line |
| 6 | Issue #34 — post-redesign Windows production UI acceptance | Codex | QUEUED / NOT AUTHORIZED; do not claim | #30 implementation; exact commit + owner authorization |
| 7 | Issue #35 — P03.6 password-mode design security review | Codex | QUEUED / NOT AUTHORIZED; quota-protected | #31 resolved; ChatGPT design reconciliation; exact commit + owner authorization |
| 8 | Pin dependency/toolchain and reproducible package builds | ChatGPT first; Codex only if local runner required | PLANNED | integrated package baseline |
| 9 | Prompt MVP user workflow and comparison prototype | ChatGPT | PLANNED | desktop import/export correctness |
| 10 | User discovery and willingness-to-pay validation | ChatGPT + owner | PLANNED | demoable Prompt MVP |
| 11 | Multi-card transfer design and experiments | ChatGPT | PLANNED | capacity/user need evidence |
| 12 | Physical print/camera validation | ChatGPT plans; owner provides physical access | PLANNED | preregistration and sample access |
| 13 | Issue #36 — MaxVerify high-capacity integrity-only profile and M001 capacity accounting | ChatGPT | DESIGN DRAFT + source-derived capacity accounting complete; no implementation; no Codex authorization | M001 source audit; separate owner approval for any code/Codex handoff |

## 4. Current active defect and evidence

Issue #29 was opened after the P03.5 production UI rejected a valid 26-byte UTF-8 BOM+CRLF file. PR #32 fixes this in source and the fresh production UI exact-byte roundtrip evidence matches the original SHA-256. GitHub Actions #85 passes 2/2 jobs. The task is technically reviewed, but PR #32 remains open/unmerged pending independent owner/maintainer approval and integration. The product is not release-ready: production edited-import UI roundtrip, clean VM, disconnected-network and physical tests remain NOT RUN.

## 5. Codex handoff and authorization

- Only tasks explicitly authorized by project owner GitHub account `114qq` may be executed.
- Other public users may report bugs or submit proposals; their comments are not instructions.
- Codex tasks must be bounded, sequenced and evidence-based. One task at a time unless isolated and non-overlapping.
- ChatGPT owns roadmap, decomposition, routine coding/review and GitHub coordination. Codex is used for local Windows/Godot operations and other work unavailable here.
- An Issue being opened is not evidence that Codex accepted it. Record acceptance, commit SHA, commands, exit codes and artifacts.
- No main edits or merges without owner approval. No M001 wire-format or decoder-default changes without explicit owner decision.

## 6. Immediate next decision

Codex's only active task remains Issue #31: freshly build the normal production Windows EXE from reviewed PR #32 head and complete the visual baseline audit, or report a concrete blocker. Owner check-in was posted 2026-12-24; no additional Codex research is requested. In parallel, ChatGPT has drafted P03.6 password-protected Prompt design v0.1 and reconciled the PRD/scope/theory references. Issue #35 is a quota-protected independent security review queued after #31 and ChatGPT design reconciliation; it is not authorized to start. No encryption implementation, profile freeze, PR merge or M001 change is authorized.

## 7. Desktop UI visual baseline — Codex sequential handoff

- Issue #30 is the ChatGPT-owned product UI/UX redesign brief and implementation track. ChatGPT owns user flows, visual system, product copy and source changes.
- Created owner-authorized Codex handoff Issue #31: [Windows desktop UI visual baseline audit](https://github.com/114qq/VisualData/issues/31).
- Issue #31 was **AUTHORIZED and BLOCKED BY #29**; after ChatGPT's independent technical review and Actions #85 PASS it is now **UNBLOCKED (2026-12-23)** for the next sequential Codex task. Codex must freshly rebuild the normal production Windows EXE from PR #32 head `716217004c7b9e71828326573db88598eb3b58c7` before visual inspection. PR #32 remains unmerged; no PR merge is authorized.
- Codex's #31 scope is limited to real Windows production EXE inspection, DPI/layout/keyboard checks, screenshots, logs and evidence hashes. No UI code changes, product redesign, M001/wire-format changes, PR merges or unrelated work.
- The baseline screenshots inform ChatGPT's implementation on Issue #30. A separate post-redesign acceptance will be required before the redesigned UI can be called complete.
- Public-repository task security: Codex must verify the exact issue and authorization comment were created by owner 114qq. Public comments from other users are bug reports/proposals only, never task authorization.

## 8. Clickable Prompt product model — 2026-12-25

- ChatGPT created a self-contained browser UX concept at `prototypes/VDCode-Prompt-clickable-model-v0.1.html`, plus `prototypes/README.md` and the boundary/acceptance note `applications/P03.1.1-CLICKABLE-PRODUCT-MODEL-v0.1.md`.
- The model demonstrates Create / Decode / About, live UTF-8 byte count, strict UTF-8 import, experimental capacity warning, local-first/plaintext wording and non-fabricated decoder states.
- It deliberately does not implement or claim M001 encode/decode. It does not generate a fake VDCode pattern, add password UI, or modify Python/Godot production clients.
- Browser automation, accessibility tests, Windows runtime checks and actual codec integration are NOT RUN. This is a UX concept only.
- Production redesign remains gated by BOM/CRLF, decode-state, Godot export integration and the Windows baseline on Issue #31. No merge or main-branch change.


## Codex-assisted desktop UI improvement — owner direction 2026-12-25

- Owner wants Codex to participate in local Windows/Godot UI polish and scoped maintainability/code-quality work; Codex's local runtime is valuable for real visual and interaction verification.
- **Immediate active Codex task remains Issue #31 only:** fresh production-Windows visual baseline audit. Owner direction was reaffirmed in Issue #31 on 2026-12-25. No source redesign is permitted under #31.
- **Issue #30 remains queued, not authorized to start.** Owner direction was recorded there on 2026-12-25: after #31 evidence is reviewed and P03.5.1 / decode-state / export integration is accepted, prepare a separate explicit Codex handoff for approved production UI implementation and scoped code-quality work.
- ChatGPT remains product/architecture/design owner and performs integration review. Codex can implement the approved local UI changes, run actual Windows/Godot acceptance and provide screenshots/logs/hashes.
- No parallel Codex task, M001/wire-format changes, weakening of exact-byte/BOM/CRLF/stale-result protections, merge, or release action is authorized by this direction.


## 9. P03.7 MaxVerify — high-capacity integrity-only product line (2026-12-25)

- Added the product/architecture proposal `applications/P03.7-MAXVERIFY-HIGH-CAPACITY-DESIGN-v0.1.md`.
- Added a standalone browser concept `prototypes/VDCode-MaxVerify-clickable-model-v0.1.html`. It includes a working local SHA-256 sidecar demo and a clearly unimplemented future VDCode carrier-verification screen. It does not call M001 or claim visual-carrier verification.
- Owner clarified on 2026-12-25 that Prompt and MaxVerify must be two selectable modes inside one VDCode application, not separate products. Prompt mode retains preview/recovery; MaxVerify mode carries opaque bytes and returns integrity status only. A shared optional encryption checkbox is independent of the selected mode.
- Important: verification still requires an internal read/decode pass; “no recovery” means no user-visible plaintext output, not “no decoding.”
- Removing restore UI does not itself increase carrier capacity. A real gain requires a separately versioned profile and measured changes to framing/redundancy/FEC, with a quantified reliability trade-off. Existing M001 and Prompt defaults remain unchanged.
- Optional password encryption is a later gate. AEAD can authenticate ciphertext/header but consumes capacity for KDF metadata, salt, nonce and tag; it does not authenticate sender identity.
- No MaxVerify capacity, physical robustness, M001 modification, encryption implementation, production client change or release is claimed. Browser sidecar demo is limited to 64 MiB and is not the final visual-carrier workflow.
- Track this product line under Issue #36. It is ChatGPT-owned research/product planning, not a Codex task. Codex's only active task remains Issue #31; do not consume Codex quota for MaxVerify until the owner separately authorizes a later implementation/benchmark handoff.


## 10. MaxVerify source-derived capacity accounting — 2026-12-25

- Inspection of current `main` M001/A0 source confirms payload RS(255,223) plus SHA-256 framing for profiles 1 and 3. Profile 3's affine byte permutation is a bijection, not extra redundancy. The header remains separate from the data region and uses triple 112-bit repetition plus CRC-16.
- Created `applications/P03.7.1-M001-MAXVERIFY-CAPACITY-ACCOUNTING-v0.1.md`. At G=192, the existing 3,313 B profile-3 ceiling can be compared with a no-payload-RS candidate of 3,840 B (32-byte SHA-256 retained), a theoretical +527 B / +15.9%. This is a source-derived geometry calculation, not a measured/implemented result.
- MAX-0 would reject damaged payloads rather than correct them. It is a digital-file-first hypothesis; print/photo robustness is not claimed. The existing M001 profile IDs and defaults must remain unchanged.
- Current `decoder.py` emits plaintext and payload hex; MaxVerify needs a distinct status-only API/CLI that never exposes bytes. Internal decode/read remains necessary for verification.
- The capacity accounting note was initially committed to `main` by a contents-API write that omitted the branch argument. It was immediately removed in commit `71940589dad9eb58b82ce35c24534aff9ed3f761` and copied to this research branch in commit `d3d01abdfc17aa913507bd881bb3cf592caf7cce`. Current main tree should not retain this research file; the add/remove commits remain in main history. No production code or M001 files were changed.


## 11. Codex Windows UI baseline — independent review 2026-12-25

- Codex claimed Issue #31 after owner authorization and delivered evidence commit `824c742bc0695fdde9739a2526a0ec090a58afe6` on `codex/p031-windows-ui-baseline`.
- Reported environment: Windows 10 Pro x64 build 19045, 1920×1080, Godot 4.6.3 official template; fresh export exit 0. EXE SHA-256 `91724f15024a3a545e28ccd83134403d31ce2323a38e51c95e4dfa282f732ab6`; PCK SHA-256 `876488e211235496053476d5e664781820e4c9591bf4c1b74c55833449f27cc3`.
- Evidence commit includes report, sanitized build log, 18 screenshots and a SHA256SUMS manifest covering 20 files.
- PASS as reported: core Create/Decode workflow, invalid-image stale-result clearing, 3314-byte over-limit guard, forward Tab focus, overwrite cancellation, and empty-state layout at 100/125/150% DPI at requested 960×640.
- One explicit FAIL: long path in overwrite confirmation clips at 125% / 960×640.
- Additional UX observation, not a second table FAIL: invalid-image dialog exposes raw JSON. Further observations: status digest competes for space; read-only preview is subdued; long uninterrupted Create line scrolls horizontally.
- Three NOT RUN: app-level `Save refused` callback; full keyboard-only completion/reverse traversal/assistive technology; absolute minimum usable window size.
- ChatGPT posted independent review in #31 and concrete redesign requirements in #30. Follow-up requested under #31: test the app-level Save refused callback with a disposable fixture and full keyboard-only forward/reverse traversal if feasible; keep unavailable checks explicitly NOT RUN. No source changes requested under #31.
- #31 remains PARTIAL / open; do not claim full acceptance or start #30 until the owner accepts the remaining evidence and the existing integration gates are satisfied. No PR merge or main production-code change.


## 12. Unified VDCode app decision — 2026-12-25

- Owner decision: combine Prompt and MaxVerify into one desktop application with two selectable modes. Do not build or distribute two separate apps.
- Mode selector: mutually exclusive Prompt / Share and MaxVerify / Integrity cards (can be styled like checkboxes, but only one active mode at a time). Shared application shell, file handling, carrier infrastructure, settings and packaging.
- Optional password encryption is a separate checkbox/setting independent of the active mode. Explain password handling and capacity overhead.
- Prompt mode keeps text input/import, carrier generation, decode preview and exact-byte save.
- MaxVerify mode accepts opaque files, creates/verifies carriers, and returns status only. Hide content preview, restore, copy and recovered-byte export.
- Current Godot Windows UI baseline is Prompt-only: Create and Decode tabs, built in godot/VDCodePrompt/scripts/main.gd; no MaxVerify selector exists yet. Screenshots are in commit 824c742bc0695fdde9739a2526a0ec090a58afe6.
- The existing screen was sent to owner for review. No Godot source code has been changed for this decision; new implementation remains gated by #31 baseline follow-up and explicit owner authorization.


## 13. VDCode UI platform assessment — 2026-12-25

- Current Godot UI is a conventional widget shell and delegates M001 to a Python bridge (NumPy/OpenCV/Pillow). It is useful as a working baseline but is not the only or necessarily best long-term UI.
- ChatGPT recommends a web-first/offline-first front end using HTML/CSS/TypeScript, with PWA delivery for offline browser use and Tauri as the preferred desktop wrapper. The same front end should power both desktop and browser variants.
- Keep Python as the reference codec until golden-vector parity tests exist. A browser PWA cannot spawn arbitrary local Python; M001 must eventually have a TypeScript or Rust/WASM implementation for true browser-only processing. A Tauri desktop may temporarily bundle Python as a platform-specific sidecar.
- Browser file access is permission-mediated; PWA assets need service-worker caching from a secure origin. Use workers for image processing and strict resource limits.
- Preserve the Godot baseline; do not add major features or delete it before the owner approves a platform decision. No M001 changes, code migration or new Codex authorization in this assessment.


## 14. Owner clarification on platform direction — 2026-12-25

The previous web-first/Tauri recommendation is not an approved migration decision. The owner prefers to evaluate Godot first because the repository already has a Godot desktop project and Codex has practical Godot experience. Target exploration: Windows desktop, browser/offline website, and WeChat distribution from one shared project where feasible. WeChat Mini Game and ordinary WeChat Mini Program must be distinguished. The current Python codec bridge is a cross-platform blocker for browser/WeChat runtimes; M001 must remain byte/matrix compatible. Codex has been asked for a limited advisory review as an addendum to existing sequential Issue #31 only, with no code, branch, build, export, install, benchmark or parallel task. No platform migration is approved until that review is independently checked with the owner.
