# A0 — Deterministic vectors / 基础测试向量
Experimental revision A0.1, not a public standard. Based on M001 and M009. Scope: binary method1 profiles1/3 only. Profile4 and other methods rejected in this verifier. No compression/encryption.

## Canonical layout
G=64,96,128,192; N=G+8; 0 dark,1 white. Coordinates (row,column), inner origin zero; outer origin offset (4,4). Four white quiet-zone cells on each side. Initialize all white. Marker top-left coordinates (0,0),(0,G−7),(G−7,0),(G−7,G−7); each 7×7 black outer border, white inner ring, black central 3×3; bottom-right marker center white. Reserve clipped 9×9 rectangle around each marker (one-cell separator). Timing row7/col7 and calibration row G−8, index i=8..G−9, value (i−8) mod2. Data square rows/cols8..G−9, row-major. Header slots all ring cells not reserved by marker/separator/timing/calibration, row-major. Three consecutive copies of 112 header bits, remaining slots white. Majority per corresponding bit, then CRC. This resolves earlier separator and copy ordering ambiguity without changing field definitions. Matrix canonical serialization ASCII 0/1, one row per line, LF including final LF, no BOM. Hash this exact byte sequence, not PNG.
D=(G−16)^2,J=floor(D/2040),S=255J,capacity=223J−32. G64/96/128/192 capacity191/637/1306/3313 bytes. Header slot count: ring area 32G−256 minus four 8×8 marker reservations minus 3(G−16) timing/calibration cells =29G−464; G64=1392, G96=2320.
## H0
Big endian fields magic u16 0x5644, revision u8 0, method u8 1, G u16, bits u8 1, profile u8 1 or3, length u32, CRC u16. CRC covers first12 bytes. CRC16/CCITT-FALSE init FFFF, poly1021, nonreflected, xorout0. For each byte XOR into high byte; repeat8: shift left, XOR1021 if previous high bit set, mask FFFF. ASCII 123456789 ->29b1.
## GF256 and RS
Polynomial basis x^8+x^4+x^3+x²+1 (0x11D), alpha=02. Addition XOR. Multiply by shift/XOR reduction; independent check carryless product then polynomial long division. 0x53*0xCA=0x8F. alpha order255, inverse a^254. Generator g(x)=product i=0..31 (x+alpha^i). Coefficients descending: 01744034ae367e10c2a221219db0c5e10c3b37fde4942fb3b9188afd148e37ac58. Data bytes highest degree first. Append32 zero bytes; divide by g using XOR subtraction; append remainder to original223 bytes. Verify all32 evaluations at alpha^i zero. Unique correction guarantee 2e+v<=32; actual correction NOT implemented in this run.
## Frame and mapping
F=payload||SHA256(payload)||zero pad to223J. SHA256 empty e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855. Split consecutive223-byte blocks, RS encode. Interleaved t=J*j+i is byte j of block i. Profile1 a=1; profile3 smallest integer a>=ceil(sqrt(S)) coprime to S. placed[(a*t) mod S]=stream[t]. Inverse reads same index; erasure flags must follow same map. Serialize MSB first, fill data cells row-major, unused white. Example S15,a4,c2 maps0..4 to2,6,10,14,3 (illustrative M009, actual c0).
## Language-neutral procedure
ENCODE: validate G/profile/length; build H0 and CRC; frame/hash/pad; RS divide; interleave; permute; draw layout; write header copies and data; serialize matrix.
VERIFY_MATRIX: validate dimensions and binary alphabet; majority header, CRC and fields; bound length; extract bits; inverse permutation and interleave; check syndromes; concatenate systematic bytes; verify hash and zero padding; return exact payload or explicit failure. This is a known-grid verifier, not a locator or corrective decoder. A1 must add fixed pattern validation, orientation/geometry, erasure propagation and correction.
## Acceptance
All field values, frame bytes, parity, interleaved bytes, placed bytes and canonical matrix must match fixtures. Independent implementation must reproduce digests without reading expected outputs as inputs. Negative cases: invalid G/profile, oversize, malformed dimensions, CRC corruption, nonzero syndrome, valid RS with wrong hash/padding, ambiguous orientation; latter three categories not all exercised yet. Correction tests at 2e+v=32 and beyond, QR independent baseline, physical channel tests remain open. No automatic execution of decoded prompts.
See vectors.json for deterministic reconstruction inputs and expected stage digests; results.md for actual run. Full reconstructed fixtures are now in full-vectors.json; verify.py and check.py provide reproducible experiments. See A0.2.md.

## A0.2 update
[RS correction experiments](A0.2.md) — 224/224 within-radius corrections, 2 integrity rejections, 3 QR smoke tests. A0 remains partial pending full independent decoder and corrective matrix integration.

## A1.1 update
Known-boundary corrective matrix integration and fixed structure checks executed: 24/24 clean matrices, 6/6 within-radius cases, 2 fixed rejection cases, 32/36 digital image cases. See [A1.1 pilot](A1.1.md). Independent complete decoder and arbitrary scene geometry pending; gate partial.

## A1.2 pilot
[Scene geometry](A1.2.md): 14/16 exact synthetic scene recoveries; blur failures retained. Partial gate; natural backgrounds, robust fitting and local calibration pending.

## A1.3 pilot
[Robust channel development](A1.3.md): A12 6/8, revised A13 7/8, QR 7/8. Eight synthetic scenes used during development; not held-out validation or physical evidence. A1.3 remains partial.

## A1.4 pilot
[A1.4 ablation](A1.4-pilot.md): six test cases per method; A12 2/6, A13 full 4/6, no-subpixel 4/6, hard-decision 4/6, global-normalization 4/6, Wiener 4/6. The small pilot did not show a Wiener gain; fixed-pattern rejection persisted at blur sigma 3. Not a population reliability estimate.

## A1.5 research proposal
[Joint geometry–photometry–ECC inference](A1.5-joint-geometry-soft-ecc.md) proposes a bounded receiver-side hypothesis loop using marker/pilot likelihood, calibrated soft bit/byte reliability and RS candidate lists. Theory only: no implementation or new measurements. M001/H0 unchanged; incomplete search must return SEARCH_INCOMPLETE and expose no payload.
