import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { encodeM001, fromHex, gfMultiply, gfPower, getM001Parameters, rsGeneratorPolynomial, crc16CcittFalse, sha256Hex, toHex } from "./m001-rev0-encoder.mjs";

const readJson = async (url) => JSON.parse(await readFile(url, "utf8"));
const compact = await readJson(new URL("../../vectors.json", import.meta.url));
const python = await readJson(new URL("./python-boundary-vectors.json", import.meta.url));
function slowMul(a, b) {
  let p = 0;
  for (let i = 0; i < 8; i++) if ((b >>> i) & 1) p ^= a << i;
  for (let i = 14; i >= 8; i--) if ((p >>> i) & 1) p ^= 0x11d << (i - 8);
  return p & 255;
}
const roots = Array.from({ length: 32 }, (_, i) => {
  let x = 1;
  for (let j = 0; j < i; j++) x = slowMul(x, 2);
  return x;
});
function checkRS(c) {
  for (const root of roots) {
    let s = 0;
    for (const b of c) s = slowMul(s, root) ^ b;
    assert.equal(s, 0);
  }
}
function payloadOf(n) { return Uint8Array.from({ length: n }, (_, i) => (i * 73 + 19) & 255); }
async function compare(r, e) {
  assert.equal(toHex(r.header), e.header);
  assert.equal(r.multiplier, e.a);
  assert.equal(r.headerSlots, e.header_slots);
  assert.equal(await sha256Hex(r.frame), e.frame_sha256);
  if (e.first_parity) assert.equal(toHex(r.codewords[0].subarray(223)), e.first_parity);
  assert.equal(await sha256Hex(r.interleaved), e.interleaved_sha256);
  assert.equal(await sha256Hex(r.placed), e.placed_sha256);
  assert.equal(r.matrixSha256, e.matrix_sha256);
  for (const c of r.codewords) checkRS(c);
}

test("GF(256), generator and CRC known answers", () => {
  assert.equal(gfMultiply(0x53, 0xca), 0x8f);
  assert.equal(slowMul(0x53, 0xca), 0x8f);
  assert.equal(gfPower(2, 255), 1);
  assert.equal(new Set(Array.from({ length: 255 }, (_, i) => gfPower(2, i))).size, 255);
  assert.equal(toHex(rsGeneratorPolynomial()), "01744034ae367e10c2a221219db0c5e10c3b37fde4942fb3b9188afd148e37ac58");
  assert.equal(crc16CcittFalse(new TextEncoder().encode("123456789")), 0x29b1);
});

test("matches the three committed A0.1 compact fixtures", async () => {
  for (const e of compact.cases) {
    const p = fromHex(e.payload);
    const r = await encodeM001(p, { grid: e.g, profile: e.profile });
    await compare(r, e);
    assert.ok(r.matrix.every((row) => row.length === e.g + 8 && /^[01]+$/.test(row)));
  }
});

test("matches all 32 pinned Python boundary vectors", async () => {
  assert.equal(python.source, "research/A0/verify.py at main 71940589dad9eb58b82ce35c24534aff9ed3f761");
  assert.equal(python.vectors.length, 32);
  for (const [g, profile, n, payloadHash, header, a, slots, frame, interleaved, placed, matrix] of python.vectors) {
    const p = payloadOf(n), params = getM001Parameters(g, profile);
    const r = await encodeM001(p, { grid: g, profile });
    assert.equal(await sha256Hex(p), payloadHash);
    await compare(r, { header, a, header_slots: slots, frame_sha256: frame, interleaved_sha256: interleaved, placed_sha256: placed, matrix_sha256: matrix });
    assert.equal(r.frame.length, params.blockCount * 223);
    assert.equal(r.codewords.length, params.blockCount);
    assert.equal(r.matrix.length, g + 8);
    assert.equal(new DataView(r.header.buffer).getUint32(8, false), n);
    if (n === params.maxPayloadBytes) await assert.rejects(encodeM001(new Uint8Array(n + 1), { grid: g, profile }), /capacity/);
  }
});

test("snapshot input before the first await, including Node Buffer views", async () => {
  const expected = Uint8Array.of(0, 255, 65);
  const reference = await encodeM001(expected, { grid: 64, profile: 1 });
  const inputs = [
    Buffer.from([9, 0, 255, 65, 9]).subarray(1, 4),
    Uint8Array.of(9, 0, 255, 65, 9).subarray(1, 4),
    expected.slice().buffer,
  ];
  for (const input of inputs) {
    const pending = encodeM001(input, { grid: 64, profile: 1 });
    const view = input instanceof ArrayBuffer ? new Uint8Array(input) : input;
    view.fill(42);
    const result = await pending;
    assert.deepEqual(Array.from(result.payload), Array.from(expected));
    assert.deepEqual(result.frame, reference.frame);
    assert.deepEqual(result.matrix, reference.matrix);
    result.payload.fill(99);
    assert.deepEqual(Array.from(view), [42, 42, 42]);
  }
});

test("reject oversize input before asking for a copy", async () => {
  class TrackedView extends Uint8Array {
    slice() { throw new Error("unexpected copy"); }
  }
  class TrackedBuffer extends ArrayBuffer {
    slice() { throw new Error("unexpected copy"); }
  }
  for (const input of [new TrackedView(3314), new TrackedBuffer(3314)]) {
    await assert.rejects(encodeM001(input), /capacity/);
  }
});

test("rejects unsupported parameters and malformed payloads", async () => {
  await assert.rejects(encodeM001(new Uint8Array(), { grid: 65, profile: 1 }), /grid/);
  await assert.rejects(encodeM001(new Uint8Array(), { grid: 64, profile: 4 }), /profile/);
  await assert.rejects(encodeM001("not bytes", { grid: 64, profile: 1 }), /Uint8Array|ArrayBuffer/);
  assert.throws(() => getM001Parameters(64, 2), /profile/);
});
