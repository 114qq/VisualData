// Local QA only. No npm dependency or server.
const zlib = require("node:zlib");
const fs = require("node:fs");
const data = fs.readFileSync(0);
const encoded = zlib.brotliCompressSync(data, {
  params: { [zlib.constants.BROTLI_PARAM_QUALITY]: 6 },
});
if (!zlib.brotliDecompressSync(encoded).equals(data)) throw Error("Brotli mismatch");
process.stdout.write(encoded);
