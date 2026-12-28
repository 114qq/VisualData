# Provider adapter interface sketch / Provider Adapter 未来接口草案

**Status:** Proposed architecture only. No API client, authentication flow, credential storage or provider integration is implemented or authorized in this PR.

## 1. Design boundary

Layer 1 universal handoff must work with copy/paste and ordinary Markdown/JSON in any AI chat, including consumer web accounts with no API integration. Provider adapters are an optional later layer; they must not become a prerequisite for continuity.

A consumer subscription is not automatically API entitlement. Switching consumer accounts remains a manual handoff unless the provider offers a supported, user-authorized integration.

## 2. Provider-neutral data contracts

### Provider capability descriptor

Non-secret metadata only:

- `provider_id`: stable adapter identifier (e.g. `openai_api`, `gemini_api`, `anthropic_api`, `local_model`).
- `display_name`: human-readable provider label.
- `model_id`: selected model identifier.
- `endpoint_kind`: official API, authorized connector, or local runtime.
- `capabilities`: supported text, image, file, tool, streaming and cancellation features.
- `context_window`: optional integer only when verified from an authoritative current source; otherwise unknown.
- `profile_alias`: user-defined non-secret name.
- `status`: configured, unavailable, rate-limited, unsupported or unknown.

Do not persist a guessed context limit or assume that a provider exposes a capability because another model does.

### Task request

- `task_id`
- `handoff_version`
- `mode`: quick_resume, workstream, code_review or full_project
- `goal`
- `constraints`
- `repository_refs`: repository, branch and exact base/head SHAs
- `input_refs`: GitHub issue/PR/file/artifact URLs
- `acceptance_criteria`
- `requested_output`

### Provider-neutral adapter contract (conceptual pseudocode)

```text
interface ProviderAdapter:
    describe_capabilities() -> ProviderCapabilities
    validate_nonsecret_profile(profile) -> ValidationResult
    estimate_request(task, profile) -> Estimate | Unknown
    submit(task, credential_reference) -> ProviderJob
    poll_or_stream(job) -> ProviderEvent*
    cancel(job) -> CancelResult
    normalize_response(provider_event) -> NormalizedResponse
```

The adapter receives a credential reference supplied by the host's secure credential broker; it must never read credentials from a Git file, environment dump, handoff packet, issue, PR or log. The reference itself is not a secret and must not reveal a token. Credentials are requested explicitly by the user and stored outside the repository using an OS credential store or an approved secret manager.

## 3. Failure and fallback behavior

- **Rate limit / usage limit / provider unavailable:** stop new submissions, preserve the task checkpoint, update handoff, and offer the manual copy/paste prompt.
- **Context window too small:** reduce to the smallest relevant workstream packet; never silently omit owner decisions or safety constraints.
- **Unsupported files/tools:** link the GitHub source or provide a text-only fallback; do not claim the provider read an inaccessible artifact.
- **Authentication failure:** report the failure without logging credential contents; require user action.
- **Provider response malformed:** preserve raw non-sensitive diagnostic metadata, validate normalized output, and request a bounded retry only when safe.
- **Cancellation:** distinguish accepted, completed, failed and unknown states; do not report completion before confirmation.

## 4. Security and privacy

- Only official APIs and authorized connectors with explicit user consent.
- Never scrape browser cookies, reuse consumer web sessions, automate account login, impersonate a user or transfer credentials between providers.
- Never commit API keys, OAuth refresh tokens, passwords, session cookies or private account data.
- Do not send repository contents to a provider without the user's configured authorization and task scope.
- The universal manual handoff remains available if all provider integrations fail.

## 5. Staged implementation gate

1. Validate the manual Layer 1 handoff with at least two distinct providers/sessions.
2. Define a minimal adapter interface and capability contract (this document is a proposal).
3. Select one official API adapter only after the owner approves provider, data scope, authentication method and budget.
4. Keep credential access in a separate host-side broker; test redaction and failure handling.
5. Add more providers only after the first adapter's interoperability and privacy behavior are independently reviewed.

**No adapter is implemented by this document.**
