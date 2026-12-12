# T005 — QR encoding and decoding / 二维码编解码原理

Scope: conventional QR Code Model 2, versions 1–40. Tutorial, not a substitute for ISO/IEC 18004 or a conformance-tested implementation. Prerequisites: T004, T006, T007.

## 1. Structure / 结构
Version v has side N=21+4(v−1). Three 7×7 finder patterns have black/white/black run ratio 1:1:3:1:1 through their centers; white separators isolate them. Timing patterns alternate along row and column 6 (zero-based). Alignment patterns (from v2) help geometric sampling; their centers come from version-specific tables. Reserve format information, version information (v≥7), and fixed dark module (row 4v+9, column 8). A four-module quiet zone surrounds the symbol. Function modules are not payload. Reserve overlapping regions according to the standard, not by blindly summing areas.

## 2. Source encoding / 数据编码
Modes include numeric (0001), alphanumeric (0010), byte (0100), Kanji (1000), ECI (0111). Numeric groups of 3/2/1 digits use 10/7/4 bits. Alphanumeric pairs use 11 bits for 45a+b, singles 6 bits. Byte mode stores eight bits per byte. Character count widths for versions 1–9 / 10–26 / 27–40: numeric 10/12/14, alphanumeric 9/11/13, byte 8/16/16, Kanji 8/10/12. Kanji mode maps eligible Shift JIS pairs to 13 bits: subtract 0x8140 for 0x8140–0x9FFC or 0xC140 for 0xE040–0xEBBF, then high byte ×192 + low byte; only valid characters are eligible. ECI assignment 26 identifies UTF-8; do not assume all readers interpret arbitrary byte data as UTF-8. Segment optimization can use dynamic programming over input positions and mode choices, minimizing mode/count/data overhead for each version group.

Hand example: numeric 12345 → 0001 | 0000000101 | 0001111011 | 0101101. Total 31 bits before terminator. Byte example "A" in v1-L: 0100 | 00000001 | 01000001 | 0000 → 0x40 0x14 0x10. Fill remaining 16 data codewords alternating EC and 11 hex. Terminator up to four zero bits, zero alignment to byte boundary, then pad bytes to exact data capacity. Never exceed capacity.

## 3. Capacity and RS / 容量与纠错
v1-L has 19 data +7 parity codewords, v1-M 16+10, Q 13+13, H 9+17. v1-L byte mode without ECI fits floor((152−4−8)/8)=17 bytes; terminator can use remaining bits. v40-L byte maximum 2953 bytes without ECI. L/M/Q/H are not guarantees of recoverable physical area.

QR uses GF(256) with polynomial 0x11D, primitive element 2, generator roots α^0…α^(r−1). For each block, parity is remainder of x^r m(x) divided by g(x) (subtraction equals addition). Version/level tables determine data block sizes and parity counts. Split data in order; interleave data codewords across blocks, skipping exhausted blocks, then parity codewords. Append version-specific zero remainder bits. Decode by inverse interleaving; each block independently satisfies 2e+v≤r. T007's b=1 syndrome example must be adapted to QR's b=0; do not reuse its magnitude formula unchanged.

## 4. Matrix mapping / 空间排列
Start at bottom-right, traverse two-column stripes upward then downward alternately, right column first within each row. Skip column 6 and all reserved function cells. Write codeword bits MSB first, then remainder bits. Verify exactly all available cells consumed.

    PLACE(bits, reserved):
        right=N-1; upward=true; index=0
        while right>0:
            if right==6: right=5
            for row in (N-1..0 if upward else 0..N-1):
                for col in [right,right-1]:
                    if not reserved[row,col]:
                        matrix[row,col]=bits[index]; index++
            right-=2; upward=not upward
        require index==length(bits)

## 5. Masking / 掩码
For row i, column j, XOR non-function modules (including remainder bits) where predicate is true.

| ID | Predicate |
|---|---|
| 0 | (i+j) mod 2 = 0 |
| 1 | i mod 2 = 0 |
| 2 | j mod 3 = 0 |
| 3 | (i+j) mod 3 = 0 |
| 4 | (floor(i/2)+floor(j/3)) mod 2 = 0 |
| 5 | (ij mod 2)+(ij mod 3) = 0 |
| 6 | ((ij mod 2)+(ij mod 3)) mod 2 = 0 |
| 7 | (((i+j) mod 2)+(ij mod 3)) mod 2 = 0 |

Example: (i,j)=(2,3), mask 0 false, mask 2 true; a dark data module becomes light under mask 2. XOR twice restores original.

Score each candidate including its actual format bits: N1 each same-color run length l≥5 costs 3+l−5; N2 each monochrome 2×2 costs 3; N3 finder-like 1:1:3:1:1 patterns with required light margins cost 40 per qualifying occurrence (consult standard for exact boundary/run handling); N4 dark/light imbalance costs 10 per complete 5 percentage points away from 50%. Example 60% dark costs 20. A run of 7 costs 5. Choose minimum score, deterministic tie convention. Masking improves optical structure, not cryptographic security or ECC distance.

## 6. Metadata / 格式与版本信息
Format: 5 bits (level L=01,M=00,Q=11,H=10 plus 3 mask bits), BCH remainder 10 bits using generator 0x537, XOR final 15 bits with 0x5412. Example M/mask0 gives 0x5412. L/mask0: data=01000, shifted 0x2000; remainder 0x3D6; XOR (0x23D6,0x5412)=0x77C4. Version≥7: six version bits plus 12 BCH bits, generator 0x1F25, no format XOR. Both metadata types are duplicated in defined locations. BCH division uses XOR long division, not GF(256) multiplication. Format minimum distance 7 permits correction of up to 3 bit errors; reject ambiguous/out-of-range metadata. Version information also has distance at least 7. Exact placement coordinates and block tables must be taken from the applicable standard or independently verified implementation.

## 7. End-to-end algorithm / 编解码流程
    ENCODE(payload):
        choose segments, level, smallest fitting version
        serialize mode/count/data, terminator and padding
        split using version/level block table
        generate RS parity per block
        interleave and append remainder bits
        draw function patterns and place bits
        for mask in 0..7:
            apply mask only to non-function modules
            write metadata; score entire matrix
        return best matrix with quiet zone
    DECODE(image):
        detect finder candidates and estimate geometry
        infer grid dimension; refine with alignment/timing
        sample modules; estimate confidence
        decode format and version, validate consistency
        unmask and read inverse placement
        remove remainder bits; deinterleave
        RS-correct blocks; reject failures
        parse mode/count/data with bounds and ECI
        return bytes/segments or explicit failure

Detection may use thresholding, run ratios, connected components and homography (T009). Curved paper and lens distortion may need local sampling. O(N²) placement and mask scoring for fixed eight masks; RS and image processing have separate costs. QR alone does not authenticate content; VisualData must verify whole-payload integrity.

## 8. VisualData baseline / 项目实验
For a 100 mm square including quiet zone, v40 pitch=100/185≈0.541 mm; nominal 300 dpi gives 6.38 dots/module. Maximum 2953 bytes before VisualData framing, not a print guarantee. Compare one large QR with tiled smaller symbols at equal total area including all quiet zones. Use binary payload, explicit block IDs, total count, payload hash, length and duplicate/missing detection. Outer erasure code is separate. Test independent readers, exact bytes, all masks, levels, versions, ECI, block boundaries, rotation, damage, JPEG and printing. No results yet.

## References / 来源核查
- DENSO WAVE [version/capacity](https://www.qrcode.com/en/about/version.html), opened 2026-12-12, confirms dimensions and capacity dependencies.
- [Thonky QR tutorial index](https://www.thonky.com/qr-code-tutorial/), opened 2026-12-12, confirms tutorial scope; individual subpages not audited here. CC BY-NC tutorial; no tables or prose copied from it.
- ISO/IEC 18004, normative reference, full text not inspected. Detailed algorithms above are independently authored from established QR conventions and require conformance checks.
