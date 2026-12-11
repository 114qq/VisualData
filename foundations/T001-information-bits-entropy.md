# T001 — Information, bits and entropy / 信息、比特与信息熵

Status: theoretical tutorial; examples are analytical, not measured VisualData results.

## 1. Information and representation / 信息与表示

A message is a realization of a source random variable X with alphabet A and probabilities p(x). Information theory quantifies uncertainty, not semantic importance. A bit is a binary unit of information; a stored binary digit is a representation, not necessarily one bit of entropy. One byte is eight binary digits. UTF-8 uses variable-length byte sequences; count actual bytes, not characters.

若有 M 个等可能状态，区分其中一个需要 log₂ M 比特的信息。固定长度二进制表示需要 ceil(log₂ M) 位；当 M 不是 2 的幂时，可通过分组编码逼近理论值。例如 3 个状态的信息量为 1.585 bit，而单个固定长度表示需要 2 bit。

## 2. Self-information / 自信息

For an event of probability p>0, require a continuous decreasing information function I(p), I(1)=0, and additivity for independent events: I(pq)=I(p)+I(q). Put f(t)=I(2^(-t)) for t≥0. Then f(t+u)=f(t)+f(u). Additivity gives f(n)=n f(1), f(m/n)=m f(1)/n; continuity extends this to real t. Normalize f(1)=1 bit. Thus:

$$I(x)=-\log_2 p(x).$$

概率越小，自信息越大；独立事件的信息量相加。零概率事件不在实际抽样支持集内，熵中采用极限约定 0 log 0 = 0。

Example: p=1/8 gives 3 bits; p=1/2 gives 1 bit; p=1 gives 0 bits. These are ideal information quantities, not necessarily integer codeword lengths.

## 3. Shannon entropy / 香农熵

Average self-information:

$$H(X)=E[I(X)]=-\sum_{x\in A}p(x)\log_2 p(x).$$

For a finite alphabet of M states, 0≤H(X)≤log₂ M. Derivation: let u(x)=1/M. The relative entropy D(p||u)=Σ p log₂(p/u) is nonnegative by Jensen's inequality applied to -log (or ln t≤t-1). Expanding gives D(p||u)=log₂ M-H(X). Equality at the upper bound requires a uniform distribution. The lower bound follows from each term being nonnegative, with equality for a deterministic source.

例题 A：公平二元源 H=1 bit；若 p(1)=0.1，p(0)=0.9，则 H=-0.1 log₂0.1-0.9 log₂0.9≈0.4690 bit/symbol。固定一位存储仍需 1 bit/symbol；两者差值反映该模型下可利用的统计冗余。

例题 B：四状态概率 (1/2,1/4,1/8,1/8)，H=0.5+0.5+0.375+0.375=1.75 bit/symbol。前缀码 0,10,110,111 的平均长度正好 1.75，而固定长度需 2 bit/symbol。1000 个独立符号的期望编码长度为 1750 bit（不含模型、帧头、填充）。

## 4. Joint and conditional entropy / 联合熵与条件熵

$$H(X,Y)=-\sum_{x,y}p(x,y)\log_2p(x,y).$$
$$H(Y|X)=\sum_x p(x)H(Y|X=x).$$

Since p(x,y)=p(x)p(y|x), substituting and splitting the logarithm yields H(X,Y)=H(X)+H(Y|X). For independent variables H(Y|X)=H(Y). For Y=X, H(Y|X)=0.

例题 C：公平随机位 X，Y=X。两个位置看起来各有 1 bit 熵，但联合熵仅 1 bit。逐字符频率不能描述所有文本冗余；重复短语、上下文和相关性也很重要。对于平稳源，可研究熵率 lim H(X₁,…,Xₙ)/n（在相应条件下存在），而不是把单字符熵直接当作压缩极限。

## 5. Lossless coding bound / 无损编码下界

For binary prefix code lengths l_i, Kraft inequality gives K=Σ2^(-l_i)≤1. Define q_i=2^(-l_i)/K. Then:

$$L=\sum_i p_i l_i=H(p)+D(p||q)-\log_2K\ge H(p).$$

Choosing l_i=ceil(-log₂ p_i) satisfies Kraft and gives H≤L<H+1 for a finite source alphabet with positive probabilities. Block coding of n independent symbols gives per-symbol overhead <1/n in this ideal construction. This is an expected-length bound for uniquely decodable coding, not a promise for every file. Model description, container, byte alignment and finite samples add costs. No injective compressor can shorten every possible input (counting argument).

## 6. VisualData application / 项目关系

Separate original UTF-8 bytes B₀, compressed bytes Bc, framed bytes Bf, and physical symbols. Report r=Bc/B₀ (for B₀>0), not a universal constant. For a 20,000-byte prompt and hypothetical r=0.4, Bc=8000 bytes. A 100×100 mm usable grid with 0.5 mm pitch and four ideal states has 40,000 cells, 80,000 raw bits =10,000 bytes; at net fraction 0.65 it carries 6500 bytes, so this prompt does not fit under those assumptions. The physical channel may reduce capacity further. See [models](../models/README.md) and [T002](T002-shannon-channel-capacity.md).

## 7. Reproducible study / 研究问题

- How do empirical byte entropy and actual compression ratio differ across Chinese, English, JSON and repeated prompts?
- Compare single-byte and context/block models; disclose sample size and model overhead.
- Use licensed or synthetic data, record original/compressed/framed bytes, exact round-trip equality and latency. Do not infer compression performance from entropy alone.
- Pseudocode: count symbols; normalize counts; sum -p log₂ p over positive counts; report alphabet, units and sample size. Compare with a real lossless codec separately.

## References / 参考文献

1. C. E. Shannon, A Mathematical Theory of Communication, Bell System Technical Journal 27 (1948), 379–423, 623–656. DOI: https://doi.org/10.1002/j.1538-7305.1948.tb01338.x and https://doi.org/10.1002/j.1538-7305.1948.tb00917.x
2. T. M. Cover and J. A. Thomas, Elements of Information Theory, 2nd ed., Wiley, 2006, chapters 2 and 5.
3. D. A. Huffman, A Method for the Construction of Minimum-Redundancy Codes, Proceedings of the IRE 40(9), 1952, 1098–1101. https://doi.org/10.1109/JRPROC.1952.273898
4. RFC 3629, UTF-8, a transformation format of ISO 10646: https://www.rfc-editor.org/rfc/rfc3629

Bibliographic pointers from established literature; links were not independently opened in this revision. Derivations above are explanatory, not quotations.
