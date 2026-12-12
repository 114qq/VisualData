# T003 — Lossless compression / 无损压缩的数学原理

Status: theoretical tutorial, not a benchmark. Prerequisite: [T001](T001-information-bits-entropy.md).

## 1. Definition and limits / 定义与极限
For every supported byte string x, D(E(x))=x. Thus E is injective. There are 2^n strings of n bits but only 2^n−1 shorter strings, so no lossless encoder can shorten every n-bit input. Compression exploits a source distribution or repeated structure, not semantic similarity. Never normalize whitespace, Unicode or JSON unless the original bytes remain recoverable.

For a binary prefix code, Kraft's inequality Σ2^(-l_i)≤1 implies expected length L≥H(X) (T001). For a probability model q, ideal length is cross entropy:
$$-\sum p_i\log_2 q_i=H(p)+D_{KL}(p||q).$$
This follows by adding and subtracting Σp log₂p. A mismatched model costs relative entropy; q=0 for a possible event requires an escape mechanism. For dependent sources, use conditional probabilities:
$$-\log_2 q(x_1,\ldots,x_n)=\sum_{i=1}^n-\log_2 q(x_i|x_{<i}).$$
中文：上下文预测越准确，平均编码长度越短；模型、字典、帧头本身也占空间。

## 2. Huffman coding / 霍夫曼编码
Repeatedly merge the two least-weight nodes. Why optimal among binary prefix trees? An optimal full tree can place two least probable symbols at deepest sibling leaves by exchanging labels without increasing weighted path length. Merge them into a parent of weight p_a+p_b; the original cost equals reduced-tree cost plus p_a+p_b. Induction gives optimality. Ties may produce different equally optimal trees.

Example weights A:5 B:2 C:1 D:1. Merge C,D→2; merge B and CD→4; merge A and BCD→9. Codes A=0, B=10, C=110, D=111. AAAAA BBCD (spaces illustrative) requires 5+4+3+3=15 bits instead of 18 fixed-width bits. Average 15/9; model and padding excluded.

    HUFFMAN(weights):
        insert positive-weight leaves into min-priority queue
        while queue size > 1:
            a,b = remove two minimum nodes
            insert parent(weight(a)+weight(b), a,b)
        traverse tree assigning 0 to left and 1 to right
        return code lengths and codes

Use explicit empty/single-symbol conventions, deterministic tie rules or transmit canonical lengths. Decoder walks tree until leaf, resets, stops at declared output length; reject invalid or truncated streams. Heap construction O(m log m) for m symbols; traversal decoding O(encoded bits), tree O(m). Canonical codes order by length then symbol; increment previous code and left-shift by length difference. Actual formats also specify bit order.

## 3. Arithmetic coding / 算术编码
Assign cumulative probability intervals [F(a),F(a)+q(a)). Starting [L,U)=[0,1), refine with each symbol:
$$L'=L+(U-L)F(a),\quad U'=L+(U-L)(F(a)+q(a)).$$
Width after n symbols is product of conditional probabilities, hence ideal negative log width equals sequence information. A dyadic interval inside the final interval can be described with at most ceil(-log₂ width)+1 bits (choose dyadic width ≤ half the interval). Length/termination and model are extra.

Example A:3/4, B:1/4. ABA: [0,3/4) → [9/16,3/4) → [9/16,45/64). Width 9/64. Binary prefix 101 represents [5/8,3/4), which is NOT contained; 1010 represents [10/16,11/16), which is contained. Given length 3 and model, any point in this latter interval decodes ABA.

    ENCODE(sequence, model):
        L,U = 0,1
        for symbol in sequence:
            w = U-L
            L,U = L+w*F(symbol), L+w*(F(symbol)+q(symbol))
        return dyadic subinterval contained in [L,U)
    DECODE(point, length, model):
        repeat length times:
            select symbol whose cumulative interval contains point
            point = (point-F(symbol))/q(symbol)
            emit symbol

This is exact-real conceptual pseudocode, not a practical floating-point implementation. Integer range coders use renormalization, bounded cumulative counts and specified termination; adaptive models must update identically. With cumulative lookup O(log m) per symbol, conceptual decoding uses O(n log m) searches; bit complexity depends on precision. 中文：不能直接用普通浮点数处理任意长序列，否则区间会坍缩。

## 4. Dictionary methods / 字典编码
LZ77 represents repetitions as references (distance,length) to prior output; overlapping copies can be valid. Example ABABABAB → literal A, literal B, copy(2,6). In a toy format with 1-bit token tags, 8-bit literals, 4-bit distance and 4-bit length, cost=9+9+9=27 bits versus 64 raw bits, excluding headers. This is not DEFLATE wire format.

    ENCODE(input, window):
        while unread bytes remain:
            find longest permitted previous match
            if match token cheaper than literals: emit distance,length; advance length
            else: emit literal; advance one
    DECODE(tokens, output_limit):
        for token:
            if literal: append byte within limit
            else: validate 1<=distance<=output_length and length within limit
                  repeat length times: append output[output_length-distance]

Naive search O(n W Lmax) upper bound with window W and max match length Lmax; hash chains or suffix structures change cost. Decoder O(output bytes), bounded history O(W) for streaming. LZ78 instead builds a phrase dictionary: emit (index of known phrase,next symbol), add phrase+symbol. Decoder rebuilds dictionary in same order; define terminal phrase, reset and size limits. Both need exact format definitions.

## 5. Candidate comparison / 方法对比

| Method | Strength | Cost/limitation |
|---|---|---|
| RLE | Long identical runs | Expands alternating symbols |
| Huffman | Simple prefix decoding | Integer lengths, model overhead |
| Arithmetic/range | Fractional average bits | Precision, synchronization |
| LZ77/LZ78 | Repeated phrases | Search/dictionary memory |
| DEFLATE | LZ77 + Huffman, established format | Window and framing overhead |
| Zstandard | LZ-style sequences, entropy coding | Settings and dictionary dependencies |
| Brotli | LZ77, prefix codes, context and static dictionary | Encoder cost depends on settings |

RFC 1951 describes DEFLATE; RFC 8878 describes Zstandard; RFC 7932 describes Brotli. No universal ranking of ratios or speed is asserted. GZIP is a wrapper around DEFLATE, not the same format. Compare complete serialized output.

## 6. VisualData decision model / 项目模型
Let B0 be original bytes, Bc compressed bytes, Hc codec-specific overhead and Hr raw-mode overhead. Choose compressed only if Bc+Hc < B0+Hr. Include dictionary bytes unless a fixed, versioned dictionary is part of the offline decoder. A dictionary ID alone is insufficient if the dictionary cannot be recovered offline. Do not use an online AI model as a lossless decoder dependency.

Example: B0=20,000, Bc=7,000, Hc=80, Hr=40. Compressed mode costs 7080 vs 20040 bytes. If net visual capacity is 6500 bytes, it still does not fit. With 8000 net bytes it fits; no physical recovery claim follows. Compression precedes optional encryption and ECC; corrupted compressed streams may propagate errors, so verify framing and integrity and enforce decompression limits.

## 7. Experiment plan / 实验设计
Use synthetic or licensed Chinese, English, mixed JSON and repeated prompts at 1/5/10/20/50 KB (define decimal KB). Split dictionary training from held-out evaluation. Compare raw, GZIP, Zstandard, Brotli with versions/settings, dictionary cost, complete bytes, encode/decode latency, peak memory and exact byte equality. Report per-file ratios, median and total weighted ratio, failures and expansion. Test empty, random, already compressed, truncated and malicious length inputs. No measured results yet. Research question: does a prompt-specific dictionary improve net bytes after its overhead on unseen prompts?

## References / 来源核查
- [RFC 1951](https://www.rfc-editor.org/rfc/rfc1951), P. Deutsch, 1996: opened 2026-12-12; DEFLATE format and LZ77/Huffman combination.
- [RFC 8878](https://www.rfc-editor.org/rfc/rfc8878), Collet and Kucherawy, 2021: opened 2026-12-12; Zstandard format; page notes update RFC 9659.
- [RFC 7932](https://www.rfc-editor.org/rfc/rfc7932), Alakuijala and Szabadka, 2016: opened 2026-12-12; Brotli format; page notes update RFC 9841.
- Huffman (1952), A Method for the Construction of Minimum-Redundancy Codes, https://doi.org/10.1109/JRPROC.1952.273898 — DOI access failed; bibliographic pointer only.
- Ziv and Lempel (1977), A Universal Algorithm for Sequential Data Compression, https://doi.org/10.1109/TIT.1977.1055714 — DOI access failed; bibliographic pointer only.
- Cover and Thomas, Elements of Information Theory, 2nd ed., chapter 5 — textbook pointer, not reopened.

Derivations, toy formats and examples are original explanatory material, not copied specifications. RFC updates and errata need review before normative implementation.
