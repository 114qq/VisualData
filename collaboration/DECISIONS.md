# Owner decisions / 项目已确认决策

This file records explicit owner decisions. Recommendations and hypotheses belong in issues or research notes and must not be presented as accepted decisions.

## D001 — GitHub is the durable project record

**Date:** 2026-12-28  
**Decision:** Project state, source code, tasks, decisions and evidence must be recoverable from GitHub, not from one AI provider's private chat history.  
**Reason:** The owner must be able to switch GPT/Gemini/Claude, change accounts, or replace an unavailable AI without restarting research.

## D002 — P0 original VisualData 0.1 ships first

**Date:** 2026-12-28  
**Decision:** Prioritize the original offline Create → original PNG file transfer → Read → exact-byte recovery workflow.  
**Constraints:** M001 revision 0 and the 3313-byte single-card payload limit remain unchanged. Do not delay P0 for encryption, multi-card, AI-only reading, 3D carriers, natural carriers or platform ports.

## D003 — Separate project and experiment handoffs

**Date:** 2026-12-28  
**Decision:** Reuse the existing `AGENTS.md`, `collaboration/PROTOCOL.md` and `collaboration/HANDOFF.md`. Add a project-level handoff/state snapshot rather than replacing experiment-specific handoff records or the historical `RESEARCH_STATE.md`.

## D004 — AI roles are provider-independent

**Date:** 2026-12-28  
**Decision:** Use functional roles: owner, product/architecture lead, implementer, experiment runner and independent reviewer. GPT and Codex are current role assignments, not permanent vendor dependencies. Any AI/provider/account may take a role under owner direction.

## D005 — First AI Continuity MVP requires no API integration

**Date:** 2026-12-28  
**Decision:** Start with a compact, provider-neutral handoff packet and copy/paste prompt. Validate takeover with a fresh AI session/account before building API adapters, login flows or multi-agent orchestration.

## D006 — GitHub encrypted-artifact use case is a narrow follow-on

**Date:** 2026-12-28  
**Decision:** After P0 acceptance, evaluate a small GitHub artifact workflow: encrypt a small, non-credential project file locally, encode the ciphertext envelope into a VDCode PNG, and store the PNG in GitHub. Broad project-wide encryption is deferred.  
**Security boundary:** Existing Envelope V1 (#70/#72) remains a proposal. No crypto profile is approved or implemented. Never commit API keys, tokens, passwords, recovery codes or private keys, even encrypted, as a normal practice. A public repository still exposes ciphertext and metadata.

## D007 — Natural-carrier research does not block product delivery

**Date:** 2026-12-28  
**Decision:** R017 is an independent exploratory workstream. It must not consume P0 implementation capacity or change M001.
