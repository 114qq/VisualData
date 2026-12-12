# M008 — Multiscale visual encoding / 多尺度视觉编码

Experimental design; dependencies M001,T008–T010. Distinguish progressive verified payload from image approximation.

## 1. Prior art / 已有技术
Burt and Adelson (1983) developed Laplacian pyramid image representation; Mallat (1989) established orthogonal wavelet multiresolution decomposition. These are transform foundations, not evidence of print-camera data recovery. IEEE 2021 DOI 10.1109/JIOT.2021.3081555 uses multiscale localization for barcodes; that is detector scale, not layered payload. Hierarchical barcodes and scalable data-bearing patterns remain prior-art search leads. No novelty claim.

## 2. Image pyramids / 图像金字塔
G0=I; G_{l+1}=down2(h*G_l), h separable [1,4,6,4,1]/16 with reflected boundaries as candidate. Low-pass before decimation reduces aliasing, not ideal elimination. Define E as upsampling with interpolation to exact previous dimensions. L_l=G_l−E(G_{l+1}); reconstruct G_l=L_l+E(G_{l+1}) exactly in real arithmetic by definition, regardless of E; quantization loses accuracy. Pyramid storage tends to 4/3 original samples in 2D, not automatically compression. Coarse-to-fine localization can refine H from low-res marker hypotheses; use original image for fine sampling. Upsampling cannot restore absent information.

## 3. Wavelets / 小波与多分辨率
Use V_j nested approximation spaces V_j⊂V_{j+1}, increasing j means finer resolution; V_{j+1}=V_j⊕W_j for orthogonal wavelets. Haar scaling φ=1 on [0,1), zero elsewhere; ψ=+1 on [0,.5),−1 on [.5,1), zero elsewhere. Dilate/translate 2^(j/2)ψ(2^j x−k). Zero mean and unit norm; disjoint translations orthogonal, finer wavelets integrate to zero on constant coarser supports. For pair a,b, A=(a+b)/sqrt2,D=(a−b)/sqrt2; inverse a=(A+D)/sqrt2,b=(A−D)/sqrt2. A²+D²=a²+b². In 2D for patch [[a,b],[c,d]], LL=(a+b+c+d)/2, H=(a−b+c−d)/2, V=(a+b−c−d)/2, D=(a−b−c+d)/2. Transform matrix is Hadamard/2, orthogonal, inverse transpose. Example [[.8,.4],[.6,.2]]→LL1,H.4,V.2,D0; inverse recovers all four. LL-only reconstruction is constant .5. Energy original1.2=1+.16+.04. Subband naming varies; these formulas define ours. Recurse on LL for multilevel DWT; O(N) for N pixels with fixed filters, critically sampled. Boundary convention matters; Haar on even dyadic patches needs no extension. Daubechies filters are future comparison, not required.
A transform is not extra capacity: invertible transform preserves degrees of freedom; physical clipping, blur and noise constrain usable coefficients.

## 4. Candidate L2 alphabet / 双尺度字母表
Reuse L0 grid, each data cell a macrocell split into four equal quadrants. Base bit b, detail bits h,v,d. Let m=.3 if b=0 else .7, amplitude A=.08, signs sh=2h−1,sv=2v−1,sd=2d−1. Quadrants indexed x,y∈{0,1}; linear intensity I_xy=m+A[sh(−1)^x+sv(−1)^y+sd(−1)^(x+y)]. Range .06..94, no clipping ideally. Mean=m, Haar coefficients LL=2m,H=2A sh,V=2A sv,D=2A sd. Example b=1,h=1,v=0,d=1 gives [[.78,.46],[.78,.78]]; mean .7,H=.16,V=−.16,D=.16. Coarse bit independent of details under ideal equal-area averaging; real PSF and unequal sampling break this. Render sRGB from linear values, record printer tone response. At 0.5mm macrocell each quadrant .25mm, 300dpi≈2.95 printer dots/quadrant, not guaranteed usable.
H0 extension method8,bits field4, ECC profile2 (new layered frame, not profile1). Same G allowed, ring and binary header. Pilot row cycles all 16 combinations b,h,v,d natural order; unused base/detail positions default zero bits. Binary locators still at macrocell scale. Legacy readers reject new IDs. Compare a disjoint-area two-layer baseline with same total area and independent ECC, not just superposition.

## 5. Independent framing and progressive decoding / 分层恢复
Define J0=floor(Dcells/2040), J1=floor(3Dcells/2040). Both layers use RS255,223 with M001 field/root conventions and byte interleave separately. Each frame = payload segment || SHA256(segment) || zero padding to J_i*223. H0 payload length L is total original bytes, CRC as M001. Fixed split L0=min(L,223J0−32), L1=L−L0; reject negative capacity, J_i<1, L>sum capacities. Empty segment still hashed. Base stream one bit/cell row-major, detail stream three bits/cell h,v,d MSB order, independent zero fill after codewords. Full reconstruction concatenates segments only if both verified; base result explicitly PARTIAL_VERIFIED_PREFIX with total length and prefix length, never execute truncated prompt. For L1=0, base alone contains all payload but baseline FULL status still requires both frames verified; report base status separately. Segment hashes detect accidental corruption, not authenticity or malicious layer substitution; future protocol bind layers with common authenticated manifest. No external data or metadata required.
    ENCODE(payload,G):
        validate H0 method8/profile2 and split
        independently frame, RS encode and interleave each segment
        for each macrocell: take base bit and three detail bits or zero fill
        render four quadrant intensities; draw L0 and pilots
    DECODE(image):
        locate/rectify using coarse pyramid; validate header
        calibrate linear intensity from pilots; estimate local sampling
        for each macrocell:
            estimate mean from full area; classify base or erase
            if fine sampling sufficient:
                estimate quadrant means; compute Haar coefficients
                classify signs with frozen confidence thresholds
            else erase detail bits
        decode each RS stream independently, verify segment hash/padding
        if both verified: return FULL and concatenated bytes
        if base verified: return PARTIAL_VERIFIED_PREFIX
        else return FAILURE (detail diagnostic only)
Complexity O(image pixels + Dcells q² + RS); use bounded pyramid levels. Base decoding does not depend on fine decisions. Compare independent vs joint template estimates, never hallucinate missing bits.

## 6. Capacity and error / 容量与误差
At G192,Dcells30976,J0=15,J1=45, B0=3313,B1=10003,total13316 bytes; 32 bytes less than H16 because two hashes. At G96,Dcells6400,J0=3,J1=9,B0=637,B1=1975,total2612. At equal total area compare binary and disjoint-area split. Coarse-only capacity is B0, not total. If base and detail exact success probabilities p0,p1, full success P(A∩B)=p0 P(B|A), bounds max(0,p0+p1−1)..min(p0,p1). Example p0=.99,p1=.8, full .79..8; independence .792. Report P(base verified), P(full), P(detail|base), prefix length distribution, not aggregate success.
For independent quadrant noise variance σ², mean variance σ²/4; orthonormal Haar detail variance σ². Ideal base threshold .5 gives Q(.4/σ), detail sign error Q(.16/σ). Example σ=.1 gives base Q(4)≈.0000317, detail Q(1.6)≈.0548. Real blur mixes quadrants, attenuates details and may bias mean; estimate empirical covariance and confusion. Gaussian MTF from T008 predicts higher frequency attenuation; Haar square waves are broadband, not single sinusoid. At q=2 px/macrocell only one sample per quadrant, phase critical; q=1 cannot independently recover four values. Test actual sampling and aliasing. No physical performance claim.
