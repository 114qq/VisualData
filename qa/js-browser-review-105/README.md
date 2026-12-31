# #105 · Independent reproduction of the JavaScript pilot in #134

Pinned [#134 at 97a3e85](https://github.com/114qq/VisualData/commit/97a3e85fdc371092f105a7286f944f47bd62d419). The original fixture results reproduced on a different runtime. We found an input lifetime bug, an unnecessary copy and two fixture-generation issues. This branch changes the research pilot and review files only. It leaves M001 revision 0, the product and the original run records intact.

## What failed

- The [four original tests](evidence/node-old-01.txt) passed from an isolated index checkout, both before and [after regeneration](evidence/node-old-02.txt). [Two added tests](evidence/node-red-01.txt) failed against the original module. A Node [Buffer slice shares memory](https://nodejs.org/api/buffer.html#buffers-and-typedarrays). Immediately filling the source view after calling the encoder changed the frame from `00 ff 41` to `2a 2a 2a`. An independent digest of the resulting frame payload [did not match](evidence/frame-original-01.txt) the embedded digest. A 3,314-byte input also reached its copy hook before rejection.
- Check capacity first, then copy exactly the selected bytes to an owned Uint8Array before awaiting the digest. The [same probe](evidence/frame-fixed-01.txt) now reads `00 ff 41` with a matching digest. [Six Node tests](evidence/node-fixed-02.txt) passed, including offset views and oversize inputs. No new application dependency.
- On Windows the [original generator](evidence/generator-original-02.txt) wrote CRLF, adding one byte to the 12,713-byte JSON. With Python optimization it also accepted an intentionally wrong compact header. Python [can omit assert statements](https://docs.python.org/3.10/reference/simple_stmts.html#the-assert-statement). Explicit comparisons now precede writing UTF-8 bytes with a final LF. The fixture alone has an LF checkout rule. [Both modes](evidence/generator-fixed-01.txt) produced the exact committed bytes and rejected the bad header without overwriting the prior output. An [autocrlf checkout](evidence/crlf-checkout-01.txt) retained the same hash.

The [source review](evidence/source-review-01.txt) checked all eight hashes against original Git objects and the Python reference blob against main and #134. The upstream results JSON describes that original run. The new log includes updated working file hashes.

## Browser reproduction

[Original](evidence/browser-original-01.txt) and [candidate](evidence/browser-fixed-01.txt) ran in headless Chrome 159.0.8154.113, Firefox 162.0.1 and Playwright WebKit 27.2 on Windows 10. Each engine exercised the same 43 inputs per version. This counts 43 distinct cases, repeated across engines and revisions.

- Three compact examples, 32 boundary fixtures and eight seeded binary inputs covered four grids and both profiles. Seed 20261231, CPython 3.10.11. The harness alternates offset Uint8Array views and ArrayBuffers, then overwrites the caller's bytes immediately.
- Per engine per revision, all headers, frames, 255 codewords, interleaved bytes, placements, 5,368 matrix rows and matrix digests matched the Python reference. The existing Python A0 reader recovered every payload from the rows returned by the browser. All eight oversize and four invalid input checks rejected as expected.
- The [browser runner](browser.py) serves only a page and the selected module on loopback. It checks secure context, Web Crypto and TextEncoder, then uses [Playwright evaluation](https://playwright.dev/python/docs/evaluating) to get the actual rows. It requires Playwright, local Chrome, its Firefox and WebKit builds, NumPy and OpenCV. These are review tools only.

## Repeat from the repository root

Use a fresh worktree with the pinned Git objects. The Python tests use temporary copies. Pass the upstream module to the browser runner with `--module` for comparison.

~~~sh
node --test --test-reporter=tap research/A0/interop/javascript/test.mjs
python -B qa/js-browser-review-105/test_generator.py
python -B qa/js-browser-review-105/source_review.py
python -B qa/js-browser-review-105/browser.py
~~~

To repeat the direct probe, run the following module with `node --input-type=module -` from each checkout.

~~~js
import { encodeM001 } from "./research/A0/interop/javascript/m001-rev0-encoder.mjs";
import { createHash } from "node:crypto";
const data = Buffer.from([9,0,255,65,9]).subarray(1,4);
const job = encodeM001(data, {grid:64, profile:1});
data.fill(42);
const result = await job;
const payload = result.frame.subarray(0,3);
const consistent = createHash("sha256").update(payload).digest().equals(result.frame.subarray(3,35));
console.log(JSON.stringify({submitted:[0,255,65], returned:[...result.payload], frame:[...payload], digestMatchesFrame:consistent}));
if (!consistent || !Buffer.from([0,255,65]).equals(payload)) process.exitCode=1;
~~~

## Evidence and handoff

[Commands and fingerprints](manifest.json) include failures. [Raw capture hashes](evidence/origin.json) refer to combined output logs with exit markers before masking local paths and normalizing whitespace and line endings. The first negative generator run used a separate pristine expected file after regeneration. Run 02 repeated it with the unmodified test in a fresh archive of the original sources.

This reproduces byte-to-matrix behavior on clean logical matrices. The reader is existing Python code. Independent JavaScript decoding, error correction, images, camera and print behavior remain open. WebKit here is a Windows test build. Mobile Safari and device testing remain unverified. Keep #133 and #134 in draft. Ask the second reviewer to rerun the mutable input probe and the generator tests before considering integration.
