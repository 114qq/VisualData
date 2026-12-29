# #101 handoff · 2026-12-29 UTC

Codex, OpenAI. Base main `71940589dad9eb58b82ce35c24534aff9ed3f761`. Branch `ai/codex/101-preview-guides-20261229`. All changes under `launch/`. No edits to application branches, deployment, domain or payment systems. This is a preview pending owner and independent review.

## What ran

- [Package check](evidence/doc-test.txt) checked both ZIPs, their embedded SOURCE_COMMIT, the Windows inner ZIP, and the binary against the extracted codec. The actual hosted Web build created the same sample PNG in English and Simplified Chinese. Both Web reads and the Windows #93 codec recovered the exact 14 input bytes. The [guide replay](evidence/guide-test.txt) served those Web files with Python's standard HTTP server on an unused loopback port, waited for offline readiness, stopped the server, refreshed and recovered the shipped sample in Chrome.
- [Chrome](evidence/t04-chromium.txt), [Firefox](evidence/t04-firefox.txt) and [WebKit](evidence/t04-webkit.txt) each exercised 14 pages at three viewport widths, 228 local references including fragment destinations, language switching, keyboard skip and FAQ, both sample downloads, checksums and the link expiry logic. The clock tests cover both packages available, Windows expired alone and both expired. No page-initiated external requests or cookies observed. The static page has no form. No claim of a complete accessibility or security audit.
- [First attempt](evidence/initial.txt) failed. WebKit skipped implicit links with Tab. Explicit zero tab indices preserve DOM focus order. An implicit Playwright context could not open a second test page in Chrome and Firefox, so the harness now creates its context explicitly. [Second attempt](evidence/intermediate.txt) met assertions but logged loopback connection aborts in Chrome and WebKit during fast navigation. The final test waits for the language target to load. No errors in final logs.
- Desktop emulation only. Phone installation, sharing, storage eviction and real cross-device transfer remain open. No assumptions about camera scans, encryption, future products or stable availability. Keep #93, #95, #98 and #99 Draft. Request review of both languages, offline steps and the download notice.

## External link checks

All 13 distinct targets in the final Chrome log are on GitHub. The [anonymous probe](evidence/urls.txt) returned eight HTTP 200s and five transport errors. The [curl retry](evidence/curl-retry.txt) returned two 200s, a 302 for opening a new issue and two 307s for downloads. Redirects alone do not verify an artifact. No issue was created by the probe.

Using the authenticated GitHub connector, both run inventories reported live artifacts with the source commits, byte counts, digests and expiry dates recorded in [builds.json](builds.json). Both download requests returned ZIP references. Rehashed local copies of those exact outer ZIPs matched the Actions digests and inner source pins. The Windows package expires first, on 2027-01-11 UTC. Recheck before distribution. Access beyond the recorded check is unverified.

All results are software observations. No physical experiment or release approval. Commands and hashes in [manifest](manifest.json).
