# Platform evidence and integration choices · #70

Decision pending independent review. All protected-mode targets are blocked. The [RFC](ENVELOPE-V1-RFC.md) proposes a wire profile, not a library ID. No wrapper, build, audit or distribution approval is implied by upstream primitive support.

## Measured baseline

- Windows x86-64 [headless run](evidence/host.txt) on Godot 4.6.3 official, separate empty project. The [probe transcript](evidence/probe.txt) checks singleton visibility and a local PackedByteArray duplicate containing seven synthetic bytes. Even JavaScriptBridge appears in this desktop inventory. Visibility proves neither browser support nor a usable native binding. No protected API invoked.
- Existing unmodified desktop [build artifacts](https://github.com/114qq/VisualData/actions/runs/52192536966) at [#66 before follow-up tests](https://github.com/114qq/VisualData/pull/66#issuecomment-8134048337) measured 121787079 bytes Windows and 142027867 Linux at the Actions archive layer. [Hosted Windows and Linux X11 runtime evidence](https://github.com/114qq/VisualData/issues/67#issuecomment-8135352411) is for existing app paths only. No crypto size delta has been measured.
- Local candidate inventory found libcrypto-3.dll (5191960 bytes) and libssl-3.dll (787224 bytes), file version 3.0.13. Bundled runtime components do not establish an approved provider or availability of OpenSSL 3.5 APIs. Local Node 20.15.1 exposes WebAssembly and reports OpenSSL 3.0.13+quic. This is no browser test. No mobile device tests.

## Upstream documentation and proposed build choices

| Route | Evidence from upstream | Engineering assessment and review gates |
| --- | --- | --- |
| A · [libsodium 1.0.23](https://github.com/jedisct1/libsodium/releases/tag/1.0.23-RELEASE), [ISC](https://github.com/jedisct1/libsodium/blob/1.0.23-RELEASE/LICENSE) | [Argon2id](https://doc.libsodium.org/password_hashing/default_phf) and [XChaCha20-Poly1305-IETF](https://doc.libsodium.org/secret-key_cryptography/aead) supply the candidate primitives. Use explicit algorithm and numeric settings. Convert KiB to bytes for memory. | First candidate. One native dependency, extended random nonce, fewer provider choices. Verify v1.3, single lane, exact outputs and memory handling against an independent implementation. Confirm XChaCha interoperability beyond this library. Preserve license. |
| B · [OpenSSL 3.5 series](https://docs.openssl.org/3.5/man7/EVP_KDF-ARGON2/), [Apache 2.0](https://github.com/openssl/openssl/blob/openssl-3.5/LICENSE.txt) | EVP Argon2id parameters include memory in KiB, lanes and iterations. [AES-256-GCM](https://docs.openssl.org/3.5/man7/EVP_CIPHER-AES/) is the alternative AEAD. | Defer profile 2. Pin a maintained patch, explicit provider set, verify KDF availability, enforce private staging through final tag verification. GCM lifecycle needs separate review. Preserve notices, assess duplicate libcrypto, provider configuration and size. Cannot read profile 1 using this tuple. |

For each route collect audit report, covered revision, wrapper scope, advisories and remediation status before selection. Current audit coverage is unverified. For Godot 4.6.3 evaluate a narrow byte-buffer [GDExtension](https://docs.godotengine.org/en/4.6/tutorials/scripting/gdextension/what_is_gdextension.html) with matching API and export templates. Keep all long work off the UI thread. No passphrase through Python process arguments or files. Require review of copies and cancellation across the binding. Do not reuse an incidental DLL.

## Per-target feasibility hypotheses

All rows require entropy failure to abort, including on retry. Validate the actual build's [sodium random source](https://doc.libsodium.org/generating_random_data) or checked [OpenSSL RAND_bytes](https://docs.openssl.org/3.5/man3/RAND_bytes/) on the target. OS sources below are validation targets.

| Target | Route A / route B and entropy | Evidence missing before enablement |
| --- | --- | --- |
| Windows x64 | Private extension DLL linked with sodium / isolated libcrypto. Verify system BCryptGenRandom path or provider seed source. | Load in signed exported app on a clean VM, check DLL search and conflict with bundled runtime, entropy failure and memory limits. |
| Linux x86-64 | Private shared object with pinned dependencies / isolated libcrypto and provider configuration. Verify getrandom or documented system fallback. | Test glibc baseline, packaging, loader paths, sandbox entropy and peak resident memory in exported app. |
| Browser WASM | Investigate pinned [libsodium.js sumo](https://github.com/jedisct1/libsodium.js) in a Worker via [Godot bridge](https://docs.godotengine.org/en/4.6/classes/class_javascriptbridge.html). Check exposed binary APIs, generated source version and [getRandomValues](https://developer.mozilla.org/en-US/docs/Web/API/Crypto/getRandomValues) under HTTPS. B needs separately reviewed Argon2 WASM and GCM binding. | No browser build. Test CSP, worker transfer, memory growth, cancellation, RNG failure and binary round trips in real browsers. Neither Node nor native API availability is sufficient. |
| Android | Per-ABI native extension with sodium / pinned libcrypto. Check device entropy backend against platform CSPRNG, including [SecureRandom](https://developer.android.com/reference/java/security/SecureRandom) if using a platform bridge. | Missing signed APK, ABI/device coverage, background interruption and low-memory tests. |
| iOS | Embedded signed extension with static sodium / reviewed libcrypto build. Verify platform entropy backend or checked [SecRandomCopyBytes](https://developer.apple.com/documentation/security/secrandomcopybytes(_:_:_:)). | Missing Xcode build, physical device, signing, lifecycle and distribution review. |
| WeChat mini-program | Unsupported. Neither desktop bindings nor browser assumptions transfer. No verified secure random adapter. | Require official runtime API and failure behavior, WASM/worker and package limits, actual device vectors and distribution approval. No weak RNG fallback. |

## Reproducibility and handoff

Before implementation approval, GPT should review limits, metadata and the [test gates](ENVELOPE-TEST-PLAN.md). Then assign separate smoke-build work. Lock source archive digests, reviewed patch level, toolchain, wrapper, ABI, Godot build and linker flags. Record SBOM and notices, build twice on clean runners, compare binaries and explain nondeterminism. For each target compare baseline vs A vs B under identical strip and compression settings, including runtime libraries, Web transfer size, installed bytes and peak KDF memory. For mobile record each ABI and store limits. Assign an owner for upstream security updates and rerun compatibility vectors on each bump. Unknown size or resource cost stays unknown until measured.
