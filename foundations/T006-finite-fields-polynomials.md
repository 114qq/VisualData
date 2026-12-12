# T006 — Finite fields and polynomials / 有限域与多项式运算

Status: theoretical tutorial. No language or field representation is normative for VisualData.

## 1. From modular arithmetic to fields / 从模运算到域
Congruence a≡b (mod m) means m divides a−b. Addition and multiplication respect congruence. A group has an associative operation, identity and inverses; an abelian group also commutes. A ring has an additive abelian group and distributive multiplication. A field is a commutative ring with identity 1≠0 in which every nonzero element has a multiplicative inverse.

For prime p, every nonzero a modulo p has gcd(a,p)=1. Bézout gives ua+vp=1, hence u is its inverse. For composite m, a proper factor a has no inverse: a·(m/a)=0 mod m with both factors nonzero. Thus Z/mZ is a field exactly when m is prime.

例：GF(7) 中 3+6=2，3×5=1，所以 3⁻¹=5，6/3=6×5=2。模 256 的整数环不是 GF(256)，因为 2×128=0 mod 256。

## 2. Polynomials / 多项式
Over a field, polynomial addition is coefficientwise, multiplication is convolution. Degree of a product of nonzero polynomials is the sum of degrees. Division by nonzero g gives unique f=qg+r, deg r<deg g: cancel the leading term repeatedly; degree decreases, proving termination. Uniqueness follows because a nonzero multiple of g cannot have degree below deg g.

A nonconstant polynomial is irreducible if it cannot factor into two positive-degree polynomials. Over GF(2), x²+x+1 has no root at 0 or 1 and is irreducible; x²+1=(x+1)² is reducible. For degrees 2 and 3, no roots implies irreducibility; not so for higher degrees.

## 3. Extension fields / 扩域
Let f be monic irreducible of degree m over GF(p). The quotient GF(p)[x]/(f) contains exactly p^m residue polynomials of degree <m. For nonzero a, gcd(a,f)=1; polynomial Euclid gives ua+vf=1, so u mod f is an inverse. This proves the quotient is a field. Finite fields exist for every prime power and are unique up to isomorphism; this general existence theorem is stated, not proved here. Any finite field has prime characteristic p and is a finite vector space over GF(p), so its order is p^m.

GF(2^m) addition and subtraction coincide with XOR in polynomial basis. Multiplication is carryless polynomial convolution followed by reduction modulo f, not ordinary integer multiplication.

## 4. Hand example GF(8) / 手算
Choose f=x³+x+1. It has no binary root, hence irreducible. Let α=x mod f, so α³=α+1. Represent a₂x²+a₁x+a₀ by bits a₂a₁a₀.

| exponent | polynomial | integer label |
|---|---|---:|
| 0 | 1 | 1 |
| 1 | x | 2 |
| 2 | x² | 4 |
| 3 | x+1 | 3 |
| 4 | x²+x | 6 |
| 5 | x²+x+1 | 7 |
| 6 | x²+1 | 5 |
| 7 | 1 | 1 |

All seven nonzero elements occur, so α is primitive. Example 3+5=6 (011 XOR 101). Multiply (x+1)(x²+1)=x³+x²+x+1 ≡x², hence 3×5=4. Inverse of 3=α³ is α⁴=6 because α⁷=1. Division 4/3=5. Zero has no inverse or logarithm.

## 5. GF(256) / 字节域
Use an illustrative polynomial basis f=x⁸+x⁴+x³+x²+1 (hex 0x11D), used in the RFC 5510 field construction for m=8. A byte labels coefficients from x⁷ to 1. Multiplying 0x80 by 0x02 gives x⁸, reduced to 0x1D. Example 0x57×0x02=0xAE; 0xAE×0x02=0x41 under 0x11D. Different irreducible polynomials (e.g. AES uses 0x11B) produce different byte-level products; field isomorphism does not make serialized codes interchangeable. Irreducible polynomial and primitive element are separate concepts. The nonzero multiplicative group is cyclic of order q−1; a primitive element has order q−1. Check a candidate g by g^((q−1)/l)≠1 for every prime divisor l of q−1.

## 6. Language-neutral algorithms / 伪代码
    MUL(a,b,m,f):
        require 0<=a,b<2^m and valid monic irreducible f
        z=0
        repeat m times:
            if low bit of b is 1: z=z XOR a
            b=b shifted right 1
            a=a shifted left 1
            if bit m of a is 1: a=a XOR f
        return z

Invariant: z plus the product of remaining b and current a equals original product modulo f. Each iteration consumes one coefficient. O(m) word operations for word-sized m, O(m²) elementary bit operations with naive shifts/XOR.

    POW(a,e):
        z=1
        while e>0:
            if e odd: z=MUL(z,a)
            a=MUL(a,a); e=floor(e/2)
        return z
    INV(a):
        reject a=0
        return POW(a,2^m-2)

Inverse follows from Lagrange's theorem a^(q−1)=1. Alternatively use extended polynomial Euclid: repeatedly divide and update Bézout coefficients, then normalize gcd to 1. Log tables for primitive g store log(g^i)=i, exp(i)=g^i; multiply nonzero operands by adding exponents modulo q−1, divide by subtracting. O(q) table space; handle zero separately. Polynomial evaluation by Horner uses O(d) field multiplications for degree d.

## 7. Interpolation / 插值
A nonzero degree-d polynomial has at most d roots: each root factors out x−a by division, then induction. Given k distinct points, the unique degree<k interpolant is
$$P(x)=\sum_{i=1}^k y_i\prod_{j\ne i}\frac{x-a_j}{a_i-a_j}.$$
Each basis term equals 1 at its own point and 0 at others. Uniqueness follows from the root bound applied to the difference. Example over GF(7): points (1,3),(2,5) give slope (5−3)/(2−1)=2 and intercept 1, so P=1+2x. This is the basis of RS erasure recovery.

## 8. VisualData / 项目应用
Use byte-sized symbols for candidate RS blocks; specify field polynomial, basis, primitive element, evaluation points, ordering and shortening explicitly. A visual cell need not equal a field symbol: four-state cells carry two bits, four cells can represent a byte; one cell error may corrupt that byte. Compare bitwise multiplication and log tables, verify all 256² products against independent polynomial division, all 255 inverses, distributivity and interpolation. These are proposed tests, not completed implementation benchmarks.

## References / 核查
- [RFC 5510](https://www.rfc-editor.org/rfc/rfc5510), Lacan et al. (2009), opened 2026-12-12: finite-field RS erasure schemes, section 8 field construction.
- [NIST FIPS 197](https://csrc.nist.gov/pubs/fips/197/final), publication landing page opened 2026-12-12; AES is a separate example of field representation; full PDF not inspected in this revision.
- Lidl and Niederreiter, Finite Fields, 2nd ed., Cambridge University Press, 1997 — bibliographic pointer, not inspected.
- [T007](T007-reed-solomon.md) develops the coding application. Derivations and examples above are independently written tutorial material.
