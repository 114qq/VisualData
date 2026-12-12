# M010 — Multilayer composite visual encoding / 多层复合视觉编码

Experimental system architecture, not a finalized protocol. Dependencies M001–M009 and T001–T010.

## 1. Prior art / 已有技术
Imai and Hirakawa 1977 multilevel coding (DOI 10.1109/TIT.1977.1055718) combines component codes in modulation symbols; Morelos-Zaragoza et al. 2000 (DOI 10.1109/26.823553) studies UEP and multistage decoding. JAB color modules, HCCB colored triangles and Haar/Laplacian multiresolution are prior references in M003/M007/M008. RFC6330 fountain codes are possible outer tile erasure comparators. None validates the composite below. No novelty or patent clearance claim.

## 2. Architecture / 系统结构
Separate bootstrap (binary locator/header), payload container, independent layer ECC, spatial mapper, visual renderer, physical channel, inverse mapper, integrity and application. Three logical layers: L0 metadata/manifest, L1 essential payload prefix, L2 enhancement bytes. Distinguish logical layer, spatial region, optical feature and ECC class: they need not correspond one-to-one. Options: spatial multiplex (disjoint regions), feature multiplex (color/shape M007), scale multiplex (M008), and mixed layout. A simple spatial baseline is mandatory before superposition. Do not multiply alphabets that share degrees of freedom.

## 3. Joint channel / 联合信道模型
Let X=(X_c,X_s,X_o,X_t,X_m) denote color, shape, orientation, texture and scale labels, only feasible combinations in set A. Render R(X); observation Y=Q(Sampling(PSF * Warp(R(X)))+noise) with illumination and color transform included before sensor quantization. Shared nuisance Z includes print/device, pose, blur, light, clipping. W(y|x)=∫W(y|x,z)dP(z). For multiple cells, shared Z and PSF coupling mean W(Y^N|X^N) need not factor. Conditional independence is a testable approximation, not assumption of independent features.
H(X)≤log2|A|, equality uniform; chain H(X)=Σ H(X_j|X_<j). I(X;Y)=H(X)−H(X|Y)=Σ I(X_j;Y|X_<j). For 4 colors×4 shapes×4 orientations nominal64 states, if disk and ring are rotation invariant and square only tested at 0,90,180,270 (all identical), pair has two distinct axes, actual states 4×(1+1+1+2)=20, ideal log2 20≈4.322 not6 bits. Fixed single-cell mapping only4 bits unless block radix coding. Further blur collapses states. This is an illustrative symmetry calculation, not a proposed 20-state wire alphabet.
For calibrated likelihoods p(y|x), MAP chooses argmax p(x)p(y|x); multistage decoder chooses base then conditional enhancement. Soft base uncertainty can be marginalized: p(e|y)=Σ_b p(b,e|y). Hard base errors propagate; compare joint MAP, marginal MAP and bounded list decoding. Data processing I(X;decoded)≤I(X;Y). No generative guessing of missing bytes.

## 4. Concrete spatial composite C0 / 可实现基线
Use L0 G=96,128,192 (G64 insufficient for base frame below). H0 method10,bits field0 sentinel for heterogeneous alphabet, ECC profile5, revision0 experimental extension. Binary bootstrap and ring geometry unchanged; bottom pilot row cycles 20 positions: dark/light then H16 labels0..15 then dark/light, repeat. Require enough pilots and reject inadequate calibration. Legacy readers reject method10/profile5. Data region width W=G−16, first W/2 rows binary M001, remaining W/2 rows H16 M007; row-major within each. Each region has D/2 cells. Fixed physical boundary; no implicit metadata. Unused cells white. Compare alternate regions only as new variant.
J_A=floor((D/2)/2040), J_B=floor(4(D/2)/2040). A uses RS255,191 (r64), B RS255,223 (r32), GF256 0x11D alpha2 roots starting alpha^0. Each region interleaves bytes by position as M001, no affine permutation in C0. Independent frames. A begins 48-byte manifest: ASCII VD10 (4), version1 (1), reserved zero (3), total payload length u32 (4), prefix length u32 (4), SHA256(full payload) (32). Big endian. A frame = manifest||prefix||SHA256(manifest||prefix)||zero pad; B frame = suffix||SHA256(manifest||suffix)||zero pad. B verification requires A manifest; B-only recovery is diagnostic. Prefix capacity B_A=191J_A−80, suffix B_B=223J_B−32. Split min(L,B_A), reject overflow or negative capacity. Manifest lengths must agree with H0 and deterministic split. Hashes bind accidental layer mixing, not authenticity against deliberate substitution; future AEAD/signature separate. FULL only if both layer hashes, padding and full payload hash verify, even for empty suffix. PARTIAL_VERIFIED_PREFIX if A verified but B failed, with explicit total length; no execution. If A fails, FAILURE.
At G192 D30976, J_A7,J_B30, B_A1257,B_B6658,total7915 bytes (79.15 B/cm² at 100mm square). G96 D6400,J_A1,J_B6,B_A111,B_B1306,total1417. G128 D12544,J_A3,J_B12,B_A493,B_B2644,total3137. Compared H16 13348 and L2 13316 at G192, C0 sacrifices nominal capacity for a coarse binary region and stronger base parity. No evidence of better recovery. A half-area region can be entirely cropped; compare dispersed regions in future with protected layout ID.
    ENCODE(payload,G):
        validate H0 method10/profile5 and capacities
        build manifest, split prefix/suffix
        frame and RS encode A,B separately
        interleave within each; render binary top and H16 bottom
        draw fixed binary bootstrap and mixed pilots
    DECODE(image):
        locate/rectify; validate header and bounds
        calibrate binary and H16 pilots independently
        sample A and B using corresponding classifiers
        propagate erasures; inverse interleave; RS decode A
        validate manifest, prefix hash, padding, lengths
        if A invalid: FAILURE
        RS decode B; verify bound suffix hash and padding
        if B invalid or full hash mismatch: PARTIAL_VERIFIED_PREFIX
        else FULL(prefix||suffix)
Reject ambiguity; bounded retries, no external server. C0 is byte prefix not semantic prompt structure. Complexity O(image pixels+D M q²+RS) with H16 template classifier; memory bounded.

## 5. Superposed candidate C1 / 叠加研究
Research-only, no wire ID: combine M008 mean/detail with color or shape in a macrocell. Feasible reflectance constraints 0≤P_channel(x)≤1, printer gamut, minimum feature width, PSF/MTF and pilot overhead. Example P=μ_c+A Σ s_j ψ_j; require A Σ|ψ_j(x)|≤min(μ_c,1−μ_c) per channel, so saturated color has zero symmetric modulation headroom. Color calibration and detail amplitudes interact. Optimize feasible alphabet by minimum observed Mahalanobis distance and empirical mutual information; reject combinations indistinguishable under declared channel. Compare spatial C0, H16, L2 and C1 with equal area and payload. Do not assign capacity to C1 before alphabet and framing frozen.

## 6. Constrained multiobjective optimization / 优化
Decision θ=(G,region fractions,alphabet,amplitudes,pilot count,parity,permutation,classifier,threshold). Objective vector maximize (B/A,P_full,P_prefix), minimize latency, memory, ink. Feasible if lower confidence bound P_full≥p0, P_prefix≥p1, pitch≥manufacturing limit, total area≤A0, bounded compute. For exploratory utility U=(w0 B0 P_prefix+w1 B1 P_full)/A, avoid counting base twice; weights declared. Pareto dominance requires no worse on all objectives and better on at least one. Example hypothetical A=(80 B/cm²,.99,100ms), B=(100,.95,120ms), C=(70,.98,130ms): A dominates C, A/B trade off; if required .98 full recovery B infeasible. Not measured. Use finite grid search, training channel samples, common random numbers, freeze candidates, independent confirmation. Continuous relaxation for region fraction f: approximate B_A≈D f b_A k_A/(2040)−overhead, B_B similarly; integer floor and reliability make objective discontinuous. Enumerate feasible row splits rather than assume differentiability. Robust optimization across devices/scenarios, report worst stratum and confidence intervals. No automatic preference for complexity.

## 7. Evaluation / 研究问题
Can C0 preserve prefix under low resolution or grayscale copying when H16 fails? Does stronger base ECC offset region loss? Does joint classification beat independent classifiers after overhead? Compare full and prefix exact recovery separately, header failure, layer substitution negative tests, throughput and net density. See evaluation matrix and pilot. No experiments executed.
