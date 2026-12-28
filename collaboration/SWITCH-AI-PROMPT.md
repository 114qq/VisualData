# Switch AI / account prompt library

Choose only the handoff size needed. Always attach or link the repository and the listed files. The receiving AI must verify live GitHub state before editing.

## A. Quick resume — one task

> Resume VisualData task [ISSUE/PR]. Read `AGENTS.md`, `AI-HANDOFF.md`, `collaboration/TASKS.md` and the task's current handoff. Verify the live main SHA and exact task branch/base/head SHA, current PR/issue state and latest evidence. Do not reread unrelated research or old chat transcripts. Return: verified state, stale refs, blockers, owner constraints and the single next action. Work only within the task scope; record exact changes/tests/evidence and update the handoff.

## B. Workstream takeover — one product or research area

> Take over VisualData workstream [P0/P1/P2/P3]. Read `AGENTS.md`, `AI-HANDOFF.md`, `collaboration/PROJECT-HANDOFF.md`, `collaboration/PROJECT-STATE.json`, `collaboration/DECISIONS.md`, `collaboration/TASKS.md`, `collaboration/PROTOCOL.md` and only the linked workstream files/issues/PRs. Verify all live SHAs and evidence. Summarize dependencies, accepted/rejected decisions, current blockers, out-of-scope work and next action. Do not alter another workstream's branch or priority.

## C. Code-review takeover — one PR

> Independently review VisualData PR [PR NUMBER] at exact head [HEAD SHA] against base [BASE SHA]. First verify that the PR still has those exact refs. Read its task issue, diff, changed source files, test code, workflow runs and linked artifacts. Check correctness, regression risk, security, compatibility, negative cases and whether evidence actually supports each claim. Do not modify the implementer's branch. Return findings ordered by severity with file/line references, tests actually inspected, unresolved risks and an explicit verdict: approve, request changes or comment-only. Do not claim independent review if you authored the changes.

## D. Full project takeover — all priority workstreams

> You are taking over VisualData with no prior chat context. GitHub is the durable source of truth. Read `AGENTS.md`, `AI-HANDOFF.md`, `collaboration/PROJECT-HANDOFF.md`, `collaboration/PROJECT-STATE.json`, `collaboration/DECISIONS.md`, `collaboration/TASKS.md`, `collaboration/PROTOCOL.md` and `collaboration/CHANGELOG-AI.md`. Verify the live default-branch SHA, active issue states, PR base/head SHAs, workflow runs and artifacts. Do not assume snapshots are current. Identify owner priorities, all workstream dependencies, accepted decisions, prohibited changes, completed work, evidence gaps and current blockers. Return a concise understanding check and one smallest next action. Do not merge, release, access credentials or implement cryptography without explicit owner approval.

## Universal safety and evidence rules

- The repository is public: never place secrets, tokens, private prompts, passwords, cookies, private keys or sensitive user data in GitHub.
- Preserve M001 rev-0 and P0 priority; no unrelated feature work may delay the original VisualData 0.1 acceptance.
- A provider subscription does not imply API access. Never scrape cookies or automate consumer-account login.
- A green CI run does not prove clean-machine GUI, DPI or real-device acceptance.
- Separate owner decisions, verified facts, recommendations, assumptions and unknowns.
- Never claim tests ran without exact logs/artifacts. Record exact SHAs and next actions.
