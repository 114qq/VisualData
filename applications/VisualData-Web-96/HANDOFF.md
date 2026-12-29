# Web/PWA review for #96

**Status** · Executed with artifacts. Codex implemented and tested this candidate. GPT review and owner acceptance are pending.

- The Windows base is [#93](https://github.com/114qq/VisualData/pull/93) at `8ebf2f9bea1e0c403b5a28e7b07dddc55762c37d`. Product [#98](https://github.com/114qq/VisualData/pull/98) ends at `446bb9a949608b662f8ea1a8798b6ebacb613f96`. Only web/ and its workflow changed. The desktop code, test set and reference encoder are unchanged.
- [Download the hosted build](https://github.com/114qq/VisualData/actions/runs/52439425281/artifacts/18109098910) and follow the [Chinese and English guide](../../web/README.md). The ZIP SHA-256 is `18378591f50fbc113ef5a42a3dc1d75c014c1634703e3ffb1f9a0b0515082cf8`. The download requires GitHub access and is time-limited.
- [Build log](evidence/build.txt) · [Manifest](evidence/manifest.json) · [CI job and artifact records](evidence/hosted.json) · [Metrics](evidence/metrics.json) · [Versioned build instructions](https://github.com/114qq/VisualData/blob/446bb9a949608b662f8ea1a8798b6ebacb613f96/web/README.md).

## What shipped in the candidate

The shared fork of #39 and #51 was 48aa759778d911464d1ee5e816bc0794dc29fc80. Their distinct sides contained 17 and 6 commits. #45 (51db1ff) and #49 (a7ce1b4) are ancestors of #51 (393d177). The Web project takes the identical native codec and #51 image sampler, including fractional medians. It takes the strict UTF-8 regression from #39 (8825a15). The #45 picker logic now permits empty binary files and rejects empty images. The adapter retains request IDs to discard late results. No old branches were merged or rewritten.

The separate scene inherits the #93 redesign and uses its inspector, styling and SHA-256 preview checks. HTML controls give browsers native text input, file selection and downloads. The Godot scene handles the original bytes, verifies the actual PNG and draws the interactive card. The browser backend is single-threaded, extensions are off and every test checks that cross-origin isolation is off. M001 rev-0 remains plaintext. There is no JS codec port.

## Local Windows results

Windows 10 build 19045, Godot 4.6.3, Playwright 1.66.1. The build came from a clean Git archive. The table shows one local cold start, one reload after the server stopped, the sum of HTTP response body bytes with gzip and sampled process RSS at readiness.

| Engine | Viewport | Cold ms | Offline ms | Transferred bytes | RSS MiB |
| --- | --- | ---: | ---: | ---: | ---: |
| [Chrome 159.0.8154.113](evidence/chromium.json) | 1220×930 | 2031 | 750 | 9,796,021 | 857 |
| [Chrome](evidence/chromium-mobile.json) | 390×844 | 2078 | 750 | 9,796,021 | 838 |
| [Firefox 162.0.1](evidence/firefox.json) | 1220×930 | 2375 | 1672 | 9,797,069 | 948 |
| [Firefox](evidence/firefox-mobile.json) | 390×844 | 2344 | 1688 | 9,797,069 | 933 |
| [WebKit 27.2](evidence/webkit.json) | 1220×930 | 2063 | 1641 | 9,792,994 | 735 |
| [WebKit](evidence/webkit-mobile.json) | 390×844 | 2344 | 1610 | 9,792,994 | 720 |

These are local loopback timings. RSS includes the automation driver and browser helpers, including shared pages counted in multiple processes. It cannot isolate application memory. Narrow runs emulate touch and a phone viewport. Firefox uses a resized desktop viewport with touch. No physical mobile hardware or real mobile network was measured.

- The reference implementation read eight Godot fixtures. Godot read 24 Python fixtures spanning grids 64/96/128/192 and profiles 1/3. The native codec, image and 32-assertion backend suites passed.
- Each desktop engine processed typed Unicode, then reopened offline for empty, binary, BOM with mixed newlines, and maximum-size inputs. The tests clicked the shipped file controls, captured real chooser and download events and compared output digests and bytes with the actual #93 Windows codec. The narrow runs repeated text and the seven-byte binary case. The browser tests exercised the codec executable in the Windows package. The separate Windows UI acceptance remains open.
- The 3314-byte file and text inputs were rejected. Invalid, empty, oversized, corrupt and unsupported-profile images disabled recovery and cleared stale output. The unsupported profile fixture had three consistent headers and a correct CRC. The page requested no network data during the typed round trip. Observed requests and offline cache URLs were limited to application assets. These are checks of the tested flows.
- [Chromium log](evidence/chromium.txt) · [Firefox log](evidence/firefox.txt) · [WebKit log](evidence/webkit.txt) · [Windows sample](evidence/owner.txt). Raw text logs use LF and omit the local scratch path.

## Build provenance and failures

The [first integration](https://github.com/114qq/VisualData/actions/runs/52439035709) passed functionality but transferred the WASM twice. On Windows Chrome this meant 19,363,126 response bytes. The service worker was ready before taking control of the page. The fix waits for controllerchange and asserts exactly one engine transfer. [Final CI](https://github.com/114qq/VisualData/actions/runs/52439425281) passed build and three browser jobs on Ubuntu 24.04 using Chromium 161.0.8219.4, Firefox 162.0.1 and WebKit 27.2. CI compares against Python. All three engines reported a single WASM transfer per cold profile.

An [earlier probe](evidence/firefox-audio-preflight.txt) logged Firefox audio timeouts. The app now uses the Dummy audio driver. Firefox still warns about a deprecated WASM instruction and WebKit about a WebGL extension. An initial template request returned HTTP 501. Fetching the web_nothreads_release.zip member from the official 4.6.3 release with byte ranges worked and passed ZIP CRC checks. The local Playwright headless-shell download failed. Installed Chrome supplied the local Chromium run, and CI used the Playwright Chromium build.

The Windows export totals 38,257,232 bytes, or 9,701,469 summed gzip-6 bytes. The Ubuntu CI build totals the same raw size and 9,701,460 summed gzip-6 bytes. The HTTP totals in the table also count repeated shell resources. The [asset digests](evidence/assets.json) differ for the PCK and its content-versioned worker. Loading each PCK with [Godot](evidence/inspect.gd) yielded [matching hashes for all 18 compiled scripts](evidence/packs.json). The exported scene was the only differing resource in the comparison. The builds are not byte-identical. We also downloaded the CI ZIP, verified its digest and source and [repeated the Chrome/Windows package exchange](evidence/hosted-windows.txt) against those exact files.

## Review and next steps

Please check the cache lifecycle, unsupported-profile refusal, file-picker cancellation and stale-result handling. On this machine the 3313-byte Create and verification operation took approximately 3.6–4.1 seconds. The single-threaded engine can pause interaction during that work. Prioritize measuring actual phone startup, long operations, file export and storage eviction before considering another codec. Test clean installations, actual device transfer and app installation separately. No external site, account, WeChat submission or release was created.

[Browser Create](evidence/create.png) · [Windows PNG in the browser](evidence/windows-example.png) · [Narrow Create](evidence/mobile-create.png) · [Narrow Read](evidence/mobile-read.png)
