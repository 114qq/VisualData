# VisualData Project Constitution

**Authority:** These principles govern product, research, documentation, and AI-assisted work. A feature plan may explain a justified exception, but no agent may waive a non-negotiable invariant. Changes to this constitution require maintainer review and explicit project-owner approval.

## 1. User intent and decision authority

- Preserve the user's stated goal and approved scope. Ask before making a material product, compatibility, security, or release decision.
- AI agents may research, propose, implement on isolated branches, and review; they do not independently authorize merges, releases, or stable-format changes.
- GitHub is the durable project record. Chat history is not a substitute for issue links, committed specifications, or evidence.

## 2. Specifications and traceability

- Material product changes must have testable requirements and acceptance criteria before implementation.
- Plans must be grounded in the current repository, pinned base commit, and explicit technical decisions.
- Every implementation task must trace to a requirement, defect, or approved research question.
- Code, tests, documentation, and claims must converge. Do not change a requirement after the fact merely to make an implementation appear complete.

## 3. Format compatibility and data fidelity

- M001 revision 0 is a compatibility invariant: do not change its bytes, interpretation, or existing readable payloads without explicit owner approval and a separately versioned migration plan.
- Preserve arbitrary input bytes exactly. Do not silently decode, normalize, trim, re-encode, or otherwise mutate binary payloads.
- Report actual payload capacity after all framing, metadata, integrity, and encryption overhead. Never claim that the carrier's 3313-byte limit is still the available user payload when an envelope consumes part of it.
- Experimental formats such as M002 remain isolated from production until the required evidence and approval gates pass.

## 4. Security semantics must be precise

- Plain, Integrity-only, and Encrypted are distinct protection modes. State what each mode does and does not guarantee.
- Corruption detection, error correction, cryptographic authentication, and confidentiality are different properties; never conflate them.
- Do not implement custom cryptographic primitives. Use audited libraries only after architecture, platform feasibility, threat model, and interoperability review.
- Wrong passwords, malformed inputs, tampering, unsupported versions, and resource-bound violations must fail closed. Never release unauthenticated plaintext.
- Never log, commit, or transmit secrets. Do not persist passwords or inspect unrelated clipboard contents.

## 5. Evidence before claims

- Distinguish proposed, implemented-but-unexecuted, executed-with-artifacts, and independently-reproduced results.
- Record exact commands, environment/tool versions, exit status, commit SHA, test/CI links, seeds, raw artifact paths, and hashes where relevant.
- Preserve failed runs, negative results, and limitations. Do not invent logs, numbers, citations, platform support, or commits.
- A passing unit test does not prove a physical print/camera channel; a hosted desktop test does not prove manual end-user acceptance.

## 6. Research integrity and experimental isolation

- Keep scientific hypotheses, methods, and experiments language-neutral where possible.
- Predeclare payloads, seeds, channel conditions, metrics, training/held-out splits, and stopping criteria before a validation run.
- Never tune on held-out data or remove failures from reported denominators.
- Separate theoretical capacity, synthetic-channel results, and physical print/photo evidence.
- Do not promote an experimental algorithm based on a single average metric or a non-reproducible run.

## 7. Platform claims require platform evidence

- Treat Windows, Linux, WebAssembly/browser, Android, iOS, WeChat Mini Program, and other targets separately.
- An engine export template or a library's marketing claim is not a successful build/runtime test.
- State tested versions, APIs, permissions, packaging constraints, unsupported capabilities, and unverified assumptions.
- Cross-platform interoperability requires byte-identical test vectors and explicit negative tests, not just successful compilation.

## 8. Multi-agent collaboration is provider-neutral

- Any capable AI or human may take a role. Do not make project knowledge dependent on a single provider, private chat, or unavailable tool.
- Use isolated branches/worktrees, explicit task ownership, pinned source commits, and evidence-backed handoffs.
- A reviewer must inspect the actual diff and evidence. An agent cannot label its own work independently reproduced.
- If GitHub or execution tools are unavailable, provide a patch or plan and label it unexecuted.

## 9. Reliability and lifecycle correctness

- Test failure, cancellation, retry, duplicate submission, late completion, window close, worker shutdown, temporary-file cleanup, and stale UI generation where applicable.
- Do not report success until the final artifact is independently verified to the level promised by the product.
- Preserve user data on uncertain outcomes. Unknown write/worker states must not be represented as confirmed success.
- Prefer deterministic barriers/fakes over timing-sensitive sleeps for concurrency tests.

## 10. Offline-first, privacy-conscious operation

- Core encoding, decoding, and data recovery should not require a central service unless an approved feature explicitly changes this.
- Make external network use, telemetry, file access, clipboard writes, and permission requirements visible and user initiated.
- Do not read or record unrelated user clipboard content. Avoid unnecessary retention of source files and temporary artifacts.

## 11. Maintainability and proportionality

- Prefer the smallest architecture that satisfies verified requirements. Avoid adding frameworks, dependencies, agent tooling, or abstraction layers without a demonstrated need.
- Keep product implementation choices separate from language-neutral research specifications.
- Preserve existing workflows unless a reviewed migration plan replaces them.
- Do not vendor upstream tools or copy their code when a documented lightweight adaptation is sufficient.

## 12. Definition of done and release authority

- A task is complete only when its acceptance criteria are met on the final head and evidence is recorded.
- A feature is converged only when required tests pass, unresolved high-severity risks are addressed, documentation matches behavior, and all required tasks are closed or explicitly deferred by the owner.
- Draft PRs remain Draft until reviewed. No automatic merge, tag, release, or publication.
