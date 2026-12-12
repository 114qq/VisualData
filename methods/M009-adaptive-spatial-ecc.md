# M009 — Adaptive spatial ECC / 自适应纠错空间编码

Experimental compositional method, not a new physical alphabet. Dependencies M001,M008,T006,T007,T010. No validated performance.

## 1. Prior art / 已有技术
Masnick and Wolf (1967), DOI 10.1109/TIT.1967.1054054, established linear unequal error protection (UEP). NASA report on multilevel error correction discusses interleaving against bursts. RFC 5510 specifies RS for packet erasures; RFC 6330 specifies RaptorQ fountain coding, a future tile-loss comparator, not the same as correcting unknown byte errors. Imai and Hirakawa (1977) combine codes of different strengths into modulation symbols. Our design uses independent RS blocks, not a reproduction of those constructions. See source audit.

## 2. Error model / 概率与擦除
For byte i at spatial footprint Ω_i, let p_i=P(wrong and not erased), v_i=P(erased), c_i=1−p_i−v_i. These outcomes are disjoint. Cost Z_i=2 for error,1 for erasure,0 otherwise. RS(n,k) minimum distance n−k+1 (T007); unique bounded-distance recovery when ΣZ_i≤r=n−k. Proof: two candidate codewords matching outside v erased positions and each within e errors would differ in at most 2e+v positions, contradicting distance if ≤r. Beyond bound no guarantee; hash check required.
Under independent bytes, generating polynomial F(t)=∏(c_i+v_i t+p_i t²); probability outside radius =1−Σ_{j=0}^r [t^j]F(t). Dynamic programming initialize f[0]=1, then f_new[j]=c_i f[j]+v_i f[j−1]+p_i f[j−2], negative indices zero; truncate above r. O(nr) time,O(r) memory. For identical erasure-only probability v, F=(1−v+vt)^n, tail binomial. Example RS(5,3), v=.1: failure bound P(V>2)=.00856. With one unknown error and one erasure, cost3 exceeds r2. Expected cost Σ(2p_i+v_i) is not a tail guarantee. Correlation from blur, crop and glare invalidates product model; condition on shared channel Z then integrate, or simulate entire spatial masks.
Binary BEC capacity 1−v bits/use for independent erasures (T002); RS erasure recovery uses byte symbols, not individual bits. Erasure is a declared unknown, not a known wrong value.

## 3. Local reliability / 局部可靠性
Features at cell i: local contrast, pilot residual, minimum singular value of homography Jacobian (pixels/cell), clipping, blur proxy, distance to boundary, classifier margin. Estimate posterior correctness q_i on held-out labeled captures using binned calibration or logistic model q=1/(1+exp(−w^T z)). Fit by minimizing binary cross entropy; derivative wrt w is Σ(q_i−target_i)z_i. Check Brier score mean(q−target)^2 and reliability bins; do not interpret raw margins as probabilities. Byte confidence requires joint bit correctness; under independent bit errors q_byte=∏q_bit, otherwise use calibrated byte model or union bound P(any wrong)≤Σ(1−q_bit). Erase a byte if any constituent cell is erased, or calibrated byte confidence below threshold. For a single known observation with wrong probability p, expected cost of keeping is 2p versus erasing 1, suggesting p>.5, but block tail and correlations change optimal threshold. Sweep thresholds on training only; bounded retries allowed only with final hash verification.
Encoder cannot know future photo damage. Distinguish design-time adaptation to a declared channel distribution, receiver-side erasure adaptation, and feedback-based retransmission (outside static paper baseline). Never infer encoder permutation from noisy receiver reliability.

## 4. Spatial interleaving / 空间交织
Reuse L0/H0. Let J=floor(Db/2040), where D=(G−16)^2, b alphabet bits. Full-length RS blocks each 255 bytes, same GF256 polynomial 0x11D, alpha2, roots alpha^0..alpha^(r−1). Stream slot t=Jj+i maps byte j of block i. Contiguous B byte burst touches at most ceil(B/J) bytes per block; for J=15,B=120 gives 8 errors/block, cost16, within r32. Without interleaving a single block can receive all120. This is a 1D byte-aligned bound, not a 2D crop guarantee. For binary, a contiguous run of L bits touches at most ceil((L+7)/8) bytes; multibit cells may straddle bytes. Measure actual footprints.
Candidate permutation P on S=255J byte slots: P(t)=(a t+c) mod S, gcd(a,S)=1; inverse a^-1(t−c) mod S by Bezout. Example S=15,a=4,c=2: P(0..4)=2,6,10,14,3; inverse multiplier4. Baseline c=0; choose a from {1, smallest coprime >=sqrt(S), smallest coprime >=S/3}, deduplicate, reject a>=S. A permutation can worsen some damage patterns; evaluate row, column, rectangle, glare, edge crop. For each mask M compute per-block e,v from byte footprints, minimize max_i(2e_i+v_i)/r_i or empirical frame failure. Geometry/header loss is separate and cannot be repaired by payload RS.

## 5. UEP and redundancy allocation / 冗余分配
Two protection classes: critical prefix and enhancement suffix. Independent hashes and RS blocks; fixed J_A=floor(J/3) (require >=1 and J_B=J−J_A>=1). r_A=64,r_B=16 illustrative. At J15, J_A5,J_B10, total parity480 bytes equals uniform r32×15. k_A191,k_B239; capacities B_A=5×191−32=923, B_B=10×239−32=2358, total3281 bytes vs M001 3313 (extra hash). A tolerates32 errors or64 erasures/block; B tolerates8 errors or16 erasures. At G192,b1,total100cm² density32.81 B/cm². This does not guarantee A survives more often if placed in worse regions. For general J parity budget may differ; report actual overhead or compare exact matched budget. At G64 J1, UEP variant unavailable.
Optimize discrete r_i∈{16,32,48,64,80,96}, sum r_i≤R, and permutation π in finite library. Maximize Σ w_l B_l P_l(verified) or net full bytes/area subject P_full≥p0, P_A≥pA, latency≤T and minimum capacities. For independent block failures f_i, P_layer=∏(1−f_i) times header success only if independent; otherwise joint simulation. For fixed π and independent blocks, minimizing Σ−w_i log(1−f_i(r_i)) under budget is separable; DP over blocks and budget, O(J R K), K candidate parity counts. Marginal greedy improvement per byte is heuristic unless diminishing returns proved. Continuous relaxation Lagrangian Σ loss_i(r_i)+λ(Σr_i−R); interior derivative loss_i'=-λ, boundary KKT inequalities. Integer solutions need enumeration/DP, not rounding blindly. Use held-out channel conditions; robust alternative max over scenarios or worst-stratum reliability constraint.
Hand allocation example two blocks, parity budget64: costs at r16/32/48 for A .20/.05/.01, B .10/.02/.015 (hypothetical weighted loss). (16,48)=.215,(32,32)=.07,(48,16)=.11, so uniform wins this example. With A weight5, costs1.015,.27,.15, stronger A wins. Not measurements.

## 6. Candidate wire mapping / 编解码
M009 is an overlay, not method ID9. H0 retains physical method ID1 for first pilot, b1; profile3 = uniform r32 with deterministic affine permutation using smallest coprime >=sqrt(S); profile4 = fixed UEP rA64/rB16, J_A floor(J/3), same permutation. Profile1 unchanged. Profile3 uses M001 frame; profile4 uses fixed prefix split min(L,B_A), suffix remainder, each segment||SHA256(segment)||zero pad. Blocks A then B, byte-position interleave all J blocks, then P; MSB first. Unused cells white. H0 length total bytes. Reject unsupported combinations and overflow before allocation. Other alphabets or optimized allocation require new profile or protected explicit manifest; no silent variation. Partial output is integrity-checked prefix only, not authenticated; never execute.
    ENCODE(payload,G,profile):
        validate H0, compute J and fixed profile parameters
        split/frame segments; RS encode each block with its r
        interleave byte positions; apply P; serialize; render L0
    DECODE(image):
        locate/rectify; validate H0 and profile
        sample cells; calibrate confidence; mark erasures
        reconstruct bytes and erasure flags; invert P and interleave
        decode each block with declared r; verify segment hashes/padding
        return FULL only if all required segments verify
        return PARTIAL_VERIFIED_PREFIX only if A verifies in profile4
        otherwise FAILURE
Permutation O(S), reliability O(Dd) for d features, RS implementation-dependent. Bound image dimensions, hypotheses, retries and memory. No claim of interoperability until golden vectors and independent implementations.

## 7. Experiments / 实验
Compare profile1,3,4, no interleave, receiver hard vs erasure, equal parity and area; compare oracle damage map only as upper bound. Measure per-block cost histograms, calibration, full/prefix success, locator failures, latency. Sweep contiguous bursts and 2D masks separately; see shared pilot. No experiments executed.
