# T007 — Reed–Solomon error correction / Reed-Solomon 纠错原理

Status: theoretical tutorial, not a VisualData wire specification. Prerequisites: [T002](T002-shannon-channel-capacity.md), [T006](T006-finite-fields-polynomials.md).

## 1. Distance and correction / 距离与纠错
Hamming distance counts differing symbol positions. A code with minimum distance d detects up to d−1 errors and uniquely corrects up to floor((d−1)/2) errors. Proof: if two codewords are both within t of a received word, triangle inequality gives distance ≤2t, impossible for 2t<d. For v known erasures, puncturing those positions reduces distance by at most v, hence unique correction when 2e+v<d. Beyond this bound a decoder may fail or miscorrect; no guarantee.

## 2. Evaluation RS construction / 求值型 RS
Over GF(q), choose n distinct evaluation points a_i, n≤q. Encode k coefficients of P with degree<k as c_i=P(a_i). Two different polynomials differ by a nonzero polynomial of degree≤k−1, hence agree at at most k−1 points. Thus d≥n−k+1; equality is attained by a polynomial with k−1 chosen evaluation roots. Singleton bound d≤n−k+1 follows because deleting d−1 coordinates leaves an injective map into q^(n−d+1) words, so q^k≤q^(n−d+1). RS is MDS and
$$d=n-k+1,\qquad 2e+v\le n-k.$$
Any k correct distinct evaluations recover P by interpolation. Systematic evaluation encoding instead interpolates the k data values at the first k points and evaluates the remaining points. These are different message mappings.

## 3. Hand example / 手算 GF(7)
Choose n=5,k=3, points 0,1,2,3,4. P=1+2x+x². Codeword (1,4,2,2,4) modulo 7. Lose positions x=1 and x=3. Remaining values (0,1),(2,2),(4,4). Write P=a+bx+cx². a=1; 2b+4c=1; 4b+2c=3 (mod 7). Double first equation: 4b+c=2. Subtract from second: c=1; then 2b=4, b=2. Recover lost values 4 and 2. With two parity symbols, correct one unknown error OR two erasures, not both.

## 4. Cyclic systematic RS / 循环系统码
For primitive α in GF(q), conventional full length n=q−1, r=n−k, choose consecutive roots α^b,…,α^(b+r−1).
$$g(x)=\prod_{j=0}^{r-1}(x-\alpha^{b+j}).$$
Since g divides x^n−1, codewords are multiples of g of degree<n. For message polynomial m(x), divide x^r m(x) by g to obtain remainder R; c=x^r m−R is divisible by g and preserves high k coefficients. In characteristic two subtraction is XOR. The BCH bound gives distance≥r+1; alternatively a weight w≤r word with zero syndromes would yield a nonsingular w×w Vandermonde system on distinct nonzero location values, forcing all w coefficients to zero. Singleton then gives equality.

    ENCODE(message,k,r,g):
        validate message length k
        shifted = x^r * message_polynomial
        remainder = polynomial_remainder(shifted,g)
        return shifted - remainder

Shortening fixes selected information symbols to zero and omits them; decoder restores zeros in declared positions. Conventional GF(256) cyclic length≤255; extended evaluation constructions may differ. Do not assume cyclic and evaluation codewords or different root offsets are byte-identical.

## 5. Syndrome hand example / 伴随式手算
Use GF(7), α=3 (order 6), n=6,k=4,r=2,b=1. g=(x−3)(x−2)=x²+2x+6 mod 7. Choose m=1; x² mod g=5x+1; c=x²−5x−1=x²+2x+6. Coefficients low-to-high (6,2,1,0,0,0). Add error magnitude 4 at coefficient index i=2: received polynomial c+4x². S₁=y(3)=4·3²=1; S₂=y(2)=4·2²=2 mod 7. For one error, S₂/S₁=2=α², so i=2; magnitude S₁/2=4. Subtract 4 from received coefficient 5 to recover 1. Recompute both syndromes as zero. This example uses odd characteristic, so signs matter.

## 6. General syndrome decoding / 一般解码
For b=1, define X_l=α^(i_l), error magnitudes E_l, S_j=y(α^j)=Σ E_l X_l^j, j=1…r. Locator Λ(z)=∏(1−X_l z). If Λ=1+λ₁z+…+λ_t z^t, then S_j+Σ λ_h S_(j−h)=0 for j>t. This follows by substituting the sum and evaluating Λ(X_l⁻¹)=0. Berlekamp–Massey finds a shortest recurrence; Chien search tests Λ(α^(−i))=0. Magnitudes can be obtained by solving the first t syndrome equations (Vandermonde times nonzero diagonal), avoiding convention-sensitive Forney signs.

    DECODE_ERRORS(y,r):
        S = [evaluate(y,alpha^j) for j=1..r]
        if all zero: return candidate y
        Lambda = BM(S)
        t = degree(Lambda)
        reject if t=0 or 2*t>r
        positions = [i where Lambda(alpha^(-i))=0]
        reject unless count(positions)=t
        solve S_j=sum E_l*alpha^(i_l*j), j=1..t
        subtract magnitudes at positions
        reject unless all recomputed syndromes zero
        return candidate

BM recurrence pseudocode (S indexed from 0):
    C=B=1; L=0; m=1; b=1
    for N=0..r-1:
        d=S[N]+sum(C[i]*S[N-i], i=1..L)
        if d=0: m=m+1; continue
        T=copy(C)
        C=C-(d/b)*z^m*B
        if 2*L<=N:
            L=N+1-L; B=T; b=d; m=1
        else: m=m+1
    return C

Missing coefficients are zero. BM updates a recurrence to cancel the current discrepancy; when the old length is insufficient it increases to N+1−L. This is algorithm pseudocode, not a full minimality proof. Typical costs: syndrome O(nr), BM O(r²), Chien O(nt), magnitude solve O(t³) with generic elimination. Forney is a faster alternative; its exact formula depends on root offset and polynomial convention.

## 7. Mixed errors and erasures / 混合恢复
For evaluation RS, a direct reference decoder is Berlekamp–Welch. Remove v known erasures, leaving N=n−v points. For t=floor((N−k)/2), solve for monic E degree t and Q degree<k+t:
$$Q(a_i)=y_i E(a_i).$$
This is linear in k+2t unknown coefficients. If actual errors e≤t, choose E as their locator times any monic padding polynomial and Q=PE, proving existence. Any solution has Q−PE zero at N−e≥k+t points, exceeding its degree, hence Q=PE. Divide exactly and check degree and mismatch count. If N<k, fail. Gaussian elimination may have free variables; choose any consistent solution and verify.

    DECODE_MIXED(points,k):
        discard declared erasures
        reject if N<k
        t=floor((N-k)/2)
        solve linear equations for monic E and Q
        reject if inconsistent
        P,remainder=divide(Q,E)
        reject if remainder nonzero or degree(P)>=k
        reject if disagreements(P,points)>t
        return candidate P

This is a complete conceptual mixed decoder for the evaluation construction, not a drop-in cyclic decoder. For cyclic mixed decoding, use erasure locator and modified syndromes with consistent conventions; not specified here. Generic elimination O(N³) field operations, useful as a small-block reference. Always verify external payload integrity; zero syndromes alone do not prove original data recovered.

## 8. VisualData layout and reliability / 应用
Example RS(255,223) over GF(256): 32 parity bytes, rate 223/255≈87.45%, correct 16 unknown byte errors or 32 known erased bytes; e=8,v=16 also meets bound. Four-state visual cells map four cells per byte, so a damaged area is not directly equivalent to a percentage of correctable bytes. Interleave D blocks round-robin: a contiguous burst of B serialized symbol errors affects at most ceil(B/D) symbols per block if alignment and all D blocks are intact. For D=4,B=64, at most 16 per block, within the example bound; geometry failures and arbitrary 2D damage do not necessarily satisfy this model.

| Method | Strength | Limitation |
|---|---|---|
| CRC/hash | Detect corruption | No correction; hash alone not authentication |
| RS | Exact bounded symbol correction, erasures | Block length, overhead |
| BCH | Bit-error correction | Different design tradeoffs |
| LDPC | Long-block probabilistic decoding | Iterations, finite-length behavior |
| Outer erasure code | Recover missing tiles | Needs reliable tile identity |

Candidate inner RS plus outer tile erasure coding, protected bootstrap, interleaving, confidence-based erasures and integrity check. No final choice yet. Compare net bytes/cm², exact recovery, latency, failure and miscorrection across random and burst damage, physical print/photo and screenshot. Test every single error in small codes, boundary 2e+v=r, beyond-bound cases, zero errors, shortened blocks, malformed inputs. Beyond-bound tests must not demand universal detection. No physical tests or production implementation claimed.

## References / 核查
- Reed and Solomon, Polynomial Codes Over Certain Finite Fields, 1960, pp.300–304, [DOI](https://doi.org/10.1137/0108018). Publisher metadata opened 2026-12-12; full text requires access.
- [RFC 5510](https://www.rfc-editor.org/rfc/rfc5510), opened 2026-12-12: systematic RS erasure-channel construction and MDS recovery; not a specification for arbitrary unknown-error decoding.
- MacWilliams and Sloane, The Theory of Error-Correcting Codes, 1977; Massey, Shift-Register Synthesis and BCH Decoding, 1969 — bibliographic pointers, not independently opened.
- Derivations and hand examples are independent tutorial material, not quotations or a full proof of BM.
