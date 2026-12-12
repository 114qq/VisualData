# P01/P02 high-density pilot

P01: local Python standard library default compression, exact round trips (20/20). Source examples/prompt.txt SHA256 e3d7cbbc7493a805acaab505370fbeb9a428c29691bbc6b6420ebf32e63f9c77.

| sample | raw | zlib | gzip | bz2 | xz |
|---|---:|---:|---:|---:|---:|
| original |736|523|535|581|624|
| repeated 10x |7360|586|598|958|656|
| English |109|95|107|117|156|
| JSON |785|589|601|635|664|
| seeded random |736|747|759|1000|796|

English: A cinematic futuristic city floating above clouds, golden sunset, detailed architecture, volumetric lighting.
JSON: Python json.dumps with ensure_ascii=False, keys prompt,width,height, values original text,1920,1080. Random: random.Random(42).randbytes(736). gzip mtime=0. Default codec settings.

P02: exploratory color prototype, NOT interoperable M003 specification. G96, 8px/module, 832px square, existing L0 layout, H0 method3 bits2/3 profile1, binary header. Palette RGB: (0,0,0),(255,255,255),(220,35,35),(35,180,65),(35,65,220),(235,210,35),(210,35,210),(35,210,210); use first 4 or 8. Frame codec byte 1 + zlib data (524 bytes), SHA256 of stored payload, zero padding, RS255223, byte interleave, MSB first symbols. Capacity 1306/1975 bytes including codec byte. Known grid, mean RGB per cell, nearest fixed palette, RS correction, hash and padding verification, decompress and compare original. Both clean PNG and JPEG quality 90/50/20 passed (8/8). Decoder uses expected header and length from encoder, not standalone; no calibration, locator, bounded decompression, independent implementation, maximum payload, physical tests or equal reliability comparison. Local PNGs and script not uploaded. R015/M011 retained as exploratory research; direct AI decoding no longer primary requirement.
