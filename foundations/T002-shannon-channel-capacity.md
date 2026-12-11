# T002 — Shannon information theory and channel capacity / 香农信息论与信道容量

Status: theoretical tutorial; no physical measurements yet. Prerequisite: [T001](T001-information-bits-entropy.md).

## 1. Communication system / 通信系统

Source → source coding → channel coding → visual mapping → physical channel → observation → decoding. Source coding removes statistical redundancy; channel coding adds structured redundancy to resist noise. These goals are complementary. VisualData requires exact payload recovery or explicit failure.

A discrete memoryless channel (DMC) has input X, output Y, transition probabilities W(y|x), and conditional independence across uses given inputs. Print/photo channels may violate this assumption through blur, correlated damage, lighting and geometry. Treat DMC as a baseline, not a proven physical model.

## 2. Mutual information / 互信息

$$I(X;Y)=\sum_{x,y}p(x,y)\log_2\frac{p(x,y)}{p(x)p(y)}.$$

Using p(x,y)=p(y|x)p(x), expand the logarithm into log p(y|x)-log p(y), giving:

$$I(X;Y)=H(Y)-H(Y|X)=H(X)-H(X|Y).$$

It is also D(pXY||pX pY)≥0, with equality for independence. Thus mutual information measures the average uncertainty removed by observation, not semantic understanding. It is at most min(H(X),H(Y)).

例：输入为公平二元位，输出总是固定 0，则 H(X)=1、H(Y)=0、I=0；若输出完全等于输入，则 I=1 bit/use。

## 3. Capacity and coding theorem / 容量与信道编码定理

$$C=\max_{p(x)} I(X;Y)$$

Units: bits per channel use for a DMC. Under the standard memoryless assumptions, rates R<C admit sequences of sufficiently long codes with block error probability tending to zero. Rates R>C cannot achieve vanishing error. This is asymptotic, not a finite-size guarantee or a specific decoding algorithm.

Converse sketch: let uniform message M have K=2^(nR) possibilities, encoded into Xⁿ, observed as Yⁿ and estimated as Mhat. Fano's inequality gives H(M|Yⁿ)≤h₂(Pe)+Pe log₂(K-1)≤1+Pe nR. Data processing gives I(M;Yⁿ)≤I(Xⁿ;Yⁿ). For a DMC, H(Yⁿ)≤ΣH(Yᵢ), and H(Yⁿ|Xⁿ)=ΣH(Yᵢ|Xᵢ), so I(Xⁿ;Yⁿ)≤nC. Combining H(M)=nR yields R(1-Pe)≤C+1/n. Thus if Pe→0, asymptotic R≤C.

Achievability sketch (not a full proof): draw independent random codewords using an input distribution with I(X;Y)>R. Joint typicality decoding accepts a unique jointly typical codeword. The transmitted pair is typical with probability approaching one; a wrong independent codeword is jointly typical with probability approximately 2^(-nI). A union bound over about 2^(nR) wrong codewords tends to zero when R<I (with a positive typicality margin). Averaging implies existence of a good code. This does not establish a practical finite-block decoder.

## 4. Binary symmetric channel / 二元对称信道

For independent bit flips with probability p, Y=X⊕Z, Z~Bernoulli(p). Since H(Y|X)=h₂(p), independent of the input distribution, and H(Y)≤1 with equality for uniform input:

$$C_{BSC}=1-h_2(p),\qquad h_2(p)=-p\log_2p-(1-p)\log_2(1-p).$$

| Flip probability | Capacity (bit/use, approximate) |
|---|---:|
| 0 | 1 |
| 0.01 | 0.9192 |
| 0.05 | 0.7136 |
| 0.10 | 0.5310 |
| 0.50 | 0 |

例题 A：40,000 个独立二元单元，p=0.05，则渐近信息上界约 28,544 bit=3568 byte，尚未扣除定位、帧头等开销。不能把 5% 误码简单理解为只需 5% 冗余。

例题 B：不加纠错时，若 1000 位独立、p=0.01，则全部正确概率为 (0.99)^1000≈0.00004317。低单元误码率不等于高整包恢复率。

## 5. Erasure and M-state channels / 擦除与多状态信道

For a binary erasure channel with erasure probability ε, the receiver knows which positions are erased. H(X|Y)=εH(X), so I=(1-ε)H(X) and C=1-ε. Example ε=0.1 gives 0.9 bit/use. Marking uncertain cells as erasures may help practical ECC, but false confident classifications still cause errors.

For a symmetric M-state channel, correct probability 1-p and each other output probability p/(M-1). Each conditional row has entropy h₂(p)+p log₂(M-1). Uniform input gives uniform output, hence:

$$C_M=\log_2M-h_2(p)-p\log_2(M-1).$$

例题 C：四状态、p=0.10，C≈2-0.4690-0.1585=1.3725 bit/use. With 40,000 cells, ideal asymptotic bound ≈6862 bytes before non-channel overhead. This does not establish that four colors outperform binary: their error rates, pitch and calibration overhead may differ.

## 6. Gaussian channel / 高斯信道

For a real scalar additive Gaussian channel Y=X+Z, independent Z~N(0,σ²), average input power E[X²]≤P, Gaussian input maximizes output differential entropy at fixed variance. Subtracting h(Z)=0.5 log₂(2πeσ²) from the upper bound h(Y)≤0.5 log₂(2πe(P+σ²)) yields C=0.5 log₂(1+P/σ²) bits per real use. For the conventional real bandlimited AWGN model of bandwidth B Hz with total noise power N, C=B log₂(1+P/N) bit/s. Example B=1000 Hz, P/N=15 gives 4000 bit/s. These assumptions do not directly describe a printed image; spatial bandwidth, color constraints and nonlinear noise need separate models.

## 7. VisualData experimental channel / 实验信道

1. Define symbol alphabet, pitch, printer, paper, camera, lighting, angle and image processing.
2. Print known balanced randomized symbols; align captured images using fiducials.
3. Count n(x,y), including erasure output; estimate W(y|x)=n(x,y)/Σ_y n(x,y). Report sample sizes and uncertainty.
4. For declared input p(x), calculate q(y)=Σ_x p(x)W(y|x), then I=Σ p(x)W(y|x)log₂(W(y|x)/q(y)), skipping zero terms. Uniform-input I is a lower bound on the modeled DMC capacity, not necessarily its maximum. Optimize input distribution numerically if needed.
5. Check spatial correlation and repeat across independent prints/captures. A single-cell confusion matrix cannot capture burst errors or synchronization failures.
6. Test actual finite-length codes; report exact recovery probability, confidence interval, latency and net payload bytes per total cm². Use held-out trials to avoid optimistic tuning.

For a 100 cm² total print, if a measured configuration reliably recovers 5000 compressed payload bytes, density is 50 B/cm². This is an illustrative calculation only. Original text bytes and compressed payload bytes must be reported separately. Avoid double-counting ECC overhead when comparing capacity bounds and actual code rates.

## 8. Research questions / 研究问题

- How does empirical transition probability change with pitch, color, blur and camera distance?
- Are errors independent, spatially correlated, or dominated by locator failures?
- What code rate and interleaving achieve the target whole-message reliability?
- Which symbol alphabet maximizes reliable net bytes/cm² under matched physical conditions?
- How do finite-block results differ from asymptotic bounds?

## References / 参考文献

1. C. E. Shannon, A Mathematical Theory of Communication (1948), https://doi.org/10.1002/j.1538-7305.1948.tb01338.x and https://doi.org/10.1002/j.1538-7305.1948.tb00917.x
2. T. M. Cover and J. A. Thomas, Elements of Information Theory, 2nd ed., Wiley, 2006, chapters 2, 7 and 9.
3. R. M. Fano, Transmission of Information: A Statistical Theory of Communications, MIT Press, 1961.
4. Y. Polyanskiy, H. V. Poor and S. Verdú, Channel Coding Rate in the Finite Blocklength Regime, IEEE Transactions on Information Theory 56(5), 2010, 2307–2359. https://doi.org/10.1109/TIT.2010.2043769

Established bibliographic pointers, not independently opened in this revision. The coding theorem sketches are not complete proofs; examples are theoretical.
