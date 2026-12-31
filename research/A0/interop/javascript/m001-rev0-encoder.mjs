/**
 * M001 revision 0 independent JavaScript reference encoder.
 *
 * This module has no Node.js imports or third-party dependencies. It uses the
 * standard Web Crypto API for SHA-256 and can run in modern browsers or Node.js
 * runtimes that expose globalThis.crypto.subtle.
 *
 * Scope: method 1, layout revision 0, binary alphabet, ECC profiles 1 and 3.
 * This is an encoder only: it does not locate, decode, correct, encrypt, or
 * compress payloads, and it is not yet a production client implementation.
 */

const ALLOWED_GRIDS = new Set([64, 96, 128, 192]);
const ALLOWED_PROFILES = new Set([1, 3]);
const RS_DATA_BYTES = 223;
const RS_PARITY_BYTES = 32;
const RS_CODEWORD_BYTES = RS_DATA_BYTES + RS_PARITY_BYTES;
const FIELD_POLYNOMIAL = 0x11d;

export function toHex(bytes) {
  return Array.from(bytes, (value) => value.toString(16).padStart(2, "0")).join("");
}

export function fromHex(hex) {
  if (typeof hex !== "string" || hex.length % 2 !== 0 || !/^[0-9a-f]*$/i.test(hex)) {
    throw new TypeError("hex must be an even-length hexadecimal string");
  }
  const result = new Uint8Array(hex.length / 2);
  for (let i = 0; i < result.length; i += 1) {
    result[i] = Number.parseInt(hex.slice(i * 2, i * 2 + 2), 16);
  }
  return result;
}

function snapshotPayload(value, capacity) {
  const view = value instanceof ArrayBuffer ? new Uint8Array(value) : value;
  if (!(view instanceof Uint8Array)) throw new TypeError("payload must be a Uint8Array or ArrayBuffer");
  if (view.byteLength > capacity) throw new RangeError("payload exceeds M001 capacity");
  // Buffer.slice() aliases the caller's storage. Own just the selected bytes
  // before digesting so the frame and its digest refer to the same input.
  return new Uint8Array(view);
}

export function gfMultiply(left, right) {
  let a = left & 0xff;
  let b = right & 0xff;
  let result = 0;
  while (b !== 0) {
    if ((b & 1) !== 0) result ^= a;
    a <<= 1;
    if ((a & 0x100) !== 0) a ^= FIELD_POLYNOMIAL;
    b >>>= 1;
  }
  return result & 0xff;
}

export function gfPower(value, exponent) {
  let result = 1;
  for (let i = 0; i < exponent; i += 1) result = gfMultiply(result, value);
  return result;
}

function polynomialMultiply(left, right) {
  const result = new Uint8Array(left.length + right.length - 1);
  for (let i = 0; i < left.length; i += 1) {
    for (let j = 0; j < right.length; j += 1) {
      result[i + j] ^= gfMultiply(left[i], right[j]);
    }
  }
  return result;
}

export function rsGeneratorPolynomial(parityBytes = RS_PARITY_BYTES) {
  let generator = Uint8Array.of(1);
  for (let index = 0; index < parityBytes; index += 1) {
    generator = polynomialMultiply(generator, Uint8Array.of(1, gfPower(2, index)));
  }
  return generator;
}

const RS_GENERATOR = rsGeneratorPolynomial();

export function rsEncodeBlock(data) {
  if (!(data instanceof Uint8Array) || data.length !== RS_DATA_BYTES) {
    throw new TypeError(`RS data block must be exactly ${RS_DATA_BYTES} bytes`);
  }
  const work = new Uint8Array(RS_CODEWORD_BYTES);
  work.set(data);
  for (let offset = 0; offset < RS_DATA_BYTES; offset += 1) {
    const factor = work[offset];
    if (factor === 0) continue;
    for (let index = 0; index < RS_GENERATOR.length; index += 1) {
      work[offset + index] ^= gfMultiply(factor, RS_GENERATOR[index]);
    }
  }
  const codeword = new Uint8Array(RS_CODEWORD_BYTES);
  codeword.set(data, 0);
  codeword.set(work.subarray(RS_DATA_BYTES), RS_DATA_BYTES);
  return codeword;
}

export function crc16CcittFalse(bytes) {
  let crc = 0xffff;
  for (const byte of bytes) {
    crc ^= byte << 8;
    for (let bit = 0; bit < 8; bit += 1) {
      crc = ((crc << 1) ^ ((crc & 0x8000) !== 0 ? 0x1021 : 0)) & 0xffff;
    }
  }
  return crc;
}

export function getM001Parameters(grid, profile) {
  if (!ALLOWED_GRIDS.has(grid)) throw new RangeError("unsupported grid size");
  if (!ALLOWED_PROFILES.has(profile)) throw new RangeError("unsupported ECC profile");

  const dataCells = (grid - 16) ** 2;
  const blockCount = Math.floor(dataCells / (RS_CODEWORD_BYTES * 8));
  const encodedBytes = blockCount * RS_CODEWORD_BYTES;
  let multiplier = 1;
  if (profile === 3) {
    multiplier = Math.ceil(Math.sqrt(encodedBytes));
    while (greatestCommonDivisor(multiplier, encodedBytes) !== 1) multiplier += 1;
  }

  return Object.freeze({
    grid,
    symbolSize: grid + 8,
    dataCells,
    blockCount,
    encodedBytes,
    maxPayloadBytes: blockCount * RS_DATA_BYTES - 32,
    unusedDataCells: dataCells - encodedBytes * 8,
    headerSlots: 29 * grid - 464,
    multiplier,
  });
}

function greatestCommonDivisor(left, right) {
  let a = left;
  let b = right;
  while (b !== 0) {
    const remainder = a % b;
    a = b;
    b = remainder;
  }
  return Math.abs(a);
}

function makeHeader(grid, profile, payloadLength) {
  const header = new Uint8Array(14);
  const view = new DataView(header.buffer);
  view.setUint16(0, 0x5644, false);
  view.setUint8(2, 0);
  view.setUint8(3, 1);
  view.setUint16(4, grid, false);
  view.setUint8(6, 1);
  view.setUint8(7, profile);
  view.setUint32(8, payloadLength, false);
  view.setUint16(12, crc16CcittFalse(header.subarray(0, 12)), false);
  return header;
}

async function sha256(bytes) {
  const cryptoApi = globalThis.crypto;
  if (!cryptoApi || !cryptoApi.subtle || typeof cryptoApi.subtle.digest !== "function") {
    throw new Error("Web Crypto SHA-256 is unavailable in this runtime");
  }
  return new Uint8Array(await cryptoApi.subtle.digest("SHA-256", bytes));
}

export async function sha256Hex(bytes) {
  return toHex(await sha256(bytes));
}

function toBits(bytes) {
  const result = new Uint8Array(bytes.length * 8);
  let offset = 0;
  for (const byte of bytes) {
    for (let bit = 7; bit >= 0; bit -= 1) result[offset++] = (byte >>> bit) & 1;
  }
  return result;
}

function createLayout(grid) {
  const matrix = Array.from({ length: grid }, () => new Uint8Array(grid).fill(1));
  const reserved = new Set();
  const markers = [
    [0, 0],
    [0, grid - 7],
    [grid - 7, 0],
    [grid - 7, grid - 7],
  ];

  for (const [top, left] of markers) {
    for (let row = Math.max(0, top - 1); row < Math.min(grid, top + 8); row += 1) {
      for (let column = Math.max(0, left - 1); column < Math.min(grid, left + 8); column += 1) {
        reserved.add(`${row},${column}`);
      }
    }
    for (let row = 0; row < 7; row += 1) {
      for (let column = 0; column < 7; column += 1) {
        const isDark = row === 0 || row === 6 || column === 0 || column === 6 ||
          (row >= 2 && row <= 4 && column >= 2 && column <= 4);
        matrix[top + row][left + column] = isDark ? 0 : 1;
      }
    }
    if (top !== 0 && left !== 0) matrix[top + 3][left + 3] = 1;
  }

  for (let index = 8; index < grid - 8; index += 1) {
    const bit = (index - 8) % 2;
    matrix[7][index] = bit;
    matrix[index][7] = bit;
    matrix[grid - 8][index] = bit;
    reserved.add(`7,${index}`);
    reserved.add(`${index},7`);
    reserved.add(`${grid - 8},${index}`);
  }

  const dataCoordinates = [];
  for (let row = 8; row < grid - 8; row += 1) {
    for (let column = 8; column < grid - 8; column += 1) {
      dataCoordinates.push([row, column]);
    }
  }

  const headerCoordinates = [];
  for (let row = 0; row < grid; row += 1) {
    for (let column = 0; column < grid; column += 1) {
      const isRing = row < 8 || row >= grid - 8 || column < 8 || column >= grid - 8;
      if (isRing && !reserved.has(`${row},${column}`)) headerCoordinates.push([row, column]);
    }
  }

  return { matrix, dataCoordinates, headerCoordinates };
}

function interleaveCodewords(codewords) {
  const blockCount = codewords.length;
  const result = new Uint8Array(blockCount * RS_CODEWORD_BYTES);
  let offset = 0;
  for (let byteIndex = 0; byteIndex < RS_CODEWORD_BYTES; byteIndex += 1) {
    for (let blockIndex = 0; blockIndex < blockCount; blockIndex += 1) {
      result[offset++] = codewords[blockIndex][byteIndex];
    }
  }
  return result;
}

function applyPermutation(stream, multiplier) {
  const result = new Uint8Array(stream.length);
  for (let index = 0; index < stream.length; index += 1) {
    result[(multiplier * index) % stream.length] = stream[index];
  }
  return result;
}

function addQuietZone(matrix) {
  const grid = matrix.length;
  const outerSize = grid + 8;
  const rows = ["1".repeat(outerSize), "1".repeat(outerSize), "1".repeat(outerSize), "1".repeat(outerSize)];
  for (const row of matrix) rows.push(`1111${Array.from(row).join("")}1111`);
  rows.push("1".repeat(outerSize), "1".repeat(outerSize), "1".repeat(outerSize), "1".repeat(outerSize));
  return rows;
}

/**
 * Encode exact payload bytes into an M001 rev-0 binary matrix.
 *
 * @param {Uint8Array|ArrayBuffer} payload Raw bytes; no text normalization.
 * @param {{grid?: number, profile?: number}} options M001 grid and ECC profile.
 * @returns {Promise<object>} Matrix and intermediate deterministic stages.
 */
export async function encodeM001(payload, options = {}) {
  const grid = options.grid ?? 192;
  const profile = options.profile ?? 3;
  const parameters = getM001Parameters(grid, profile);
  const bytes = snapshotPayload(payload, parameters.maxPayloadBytes);

  const digest = await sha256(bytes);
  const frame = new Uint8Array(parameters.blockCount * RS_DATA_BYTES);
  frame.set(bytes, 0);
  frame.set(digest, bytes.length);

  const codewords = [];
  for (let offset = 0; offset < frame.length; offset += RS_DATA_BYTES) {
    codewords.push(rsEncodeBlock(frame.slice(offset, offset + RS_DATA_BYTES)));
  }

  const interleaved = interleaveCodewords(codewords);
  const placed = applyPermutation(interleaved, parameters.multiplier);
  const header = makeHeader(grid, profile, bytes.length);
  const { matrix, dataCoordinates, headerCoordinates } = createLayout(grid);

  if (headerCoordinates.length !== parameters.headerSlots || headerCoordinates.length < 336) {
    throw new Error("internal M001 header layout mismatch");
  }

  const headerBits = toBits(header);
  let headerBitOffset = 0;
  for (let copy = 0; copy < 3; copy += 1) {
    for (let bit = 0; bit < headerBits.length; bit += 1) {
      const [row, column] = headerCoordinates[headerBitOffset++];
      matrix[row][column] = headerBits[bit];
    }
  }

  const dataBits = toBits(placed);
  for (let bit = 0; bit < dataBits.length; bit += 1) {
    const [row, column] = dataCoordinates[bit];
    matrix[row][column] = dataBits[bit];
  }

  const rows = addQuietZone(matrix);
  const matrixBytes = new TextEncoder().encode(`${rows.join("\n")}\n`);
  const matrixSha256 = toHex(await sha256(matrixBytes));

  return {
    grid,
    profile,
    symbolSize: parameters.symbolSize,
    maxPayloadBytes: parameters.maxPayloadBytes,
    dataCells: parameters.dataCells,
    blockCount: parameters.blockCount,
    encodedBytes: parameters.encodedBytes,
    unusedDataCells: parameters.unusedDataCells,
    multiplier: parameters.multiplier,
    headerSlots: headerCoordinates.length,
    payload: bytes,
    header,
    frame,
    codewords,
    interleaved,
    placed,
    matrix: rows,
    matrixSha256,
  };
}
