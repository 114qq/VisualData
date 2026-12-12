# T004 — Spatial visual information representation / 视觉信息的空间表达

Status: theoretical design study; no print measurements. Prerequisites: [T001](T001-information-bits-entropy.md), [T002](T002-shannon-channel-capacity.md).

## 1. Spatial mapping / 空间映射
A visual encoder maps a finite message set to distinguishable patterns on a physical region. Let usable width W and height H, square pitch s in mm. Grid indices i=0…floor(H/s)-1, j=0…floor(W/s)-1 map to centers ((j+0.5)s,(i+0.5)s). N=floor(W/s)floor(H/s). If each cell independently admits M states, there are M^N patterns. An injective fixed-length binary mapping requires 2^b≤M^N, so:
$$b_{\max}=\lfloor N\log_2 M\rfloor.$$
This is a noiseless combinatorial bound; layout constraints reduce the valid pattern set. For M=3, five cells carry floor(log₂243)=7 bits, not 10. Map integer 0…127 to five base-3 digits, reject unused values. General radix conversion uses repeated division and inverse weighted sum; arbitrary precision or bounded blocks are required.

## 2. Physical area and overhead / 面积与开销
For total dimensions Wt,Ht and border q on each side, W=Wt−2q,H=Ht−2q. Reserve Nf cells for fiducials, headers and calibration; let Nd=N−Nf. For M=2^k, raw coded bits=k Nd. For a channel code rate Rc, a simplified net bound is floor(k Nd Rc/8)−Bheader (only subtract header if not already counted). Actual block rounding and padding reduce it.

Example: 100×100 mm total, q=2 mm, s=0.5 mm, N=192²=36864; reserve 2048 cells, Nd=34816. Four states, Rc=3/4, 64-byte payload header: 34816×2×0.75/8−64=6464 bytes. Density 64.64 B/cm². At hypothetical compression ratio 0.4, original capacity 16160 bytes if no other costs. Not a measured capacity.

## 3. Symbol design / 符号设计
Represent symbol a by a spatial template f_a(u,v) or feature vector μ_a. A hybrid alphabet has M1 M2 states only if all combinations are valid and distinguishable. Shape and color are not necessarily independent. A rotated circle carries no orientation information; a symmetric line has period π rather than 2π. For orientation with K equally spaced distinct angles, nearest-angle classification requires angular error < half spacing in the noiseless-feature idealization.

| Candidate | Nominal states (illustrative) | Main risk |
|---|---:|---|
| Binary contrast | 2 | Blur, threshold |
| Grayscale | 4 | Exposure, nonlinear tone |
| Color | 4 or 8 | Gamut, illumination |
| Shape | 4 | Resolution, deformation |
| Orientation | 4 | Symmetry, rotation |
| Texture | 4 | Aliasing, JPEG |
| Hybrid | 16 | Coupled errors, calibration |

No candidate is selected as final. QR is an existing monochrome baseline; JAB Code is an existing color matrix baseline, not a novel VisualData invention.

## 4. Optical sampling / 光学采样
A simplified observed image is y=Q(S(B(W_H(f))+n)), with projective warp W_H, blur B, sampling S, quantization Q, noise n. Printer dot pitch is 25.4/DPI mm. At 300 dpi, a 0.5 mm cell spans about 5.91 printer dots; if a 100 mm print spans 1200 camera pixels, it spans 6 camera pixels per cell before perspective. These are nominal sampling counts, not resolution guarantees. Alternating cells have fundamental frequency 1/(2s); ideal Nyquist sampling needs sample pitch ≤s, but sharp edges contain higher frequencies and real optics require margin. Measure blur and contrast rather than treating one pixel per cell as sufficient.

## 5. Classification and calibration / 分类与校准
For Gaussian features with common covariance Σ and equal priors, maximum likelihood minimizes Mahalanobis distance:
$$d_a^2=(z-\mu_a)^T\Sigma^{-1}(z-\mu_a).$$
Derivation: Gaussian log likelihood differs across classes only by −d²/2. With unequal priors add log p(a); unequal covariance requires determinant terms. For two scalar means separated by Δ, independent Gaussian noise σ, midpoint threshold gives error Q(Δ/(2σ)) for equal priors. Example Δ=6σ gives Q(3)≈0.00135; actual print errors need not be Gaussian. Calibrate prototypes with known patches, estimate confidence, mark ambiguous observations as erasures; validate thresholds on held-out images. Color features may use calibrated Lab; raw RGB distances depend on device and illumination.

## 6. Synchronization and layout / 定位与同步
Use quiet zone, asymmetric finder patterns, orientation marker, timing grid, protected version and dimensions, calibration patches and block IDs. Four point correspondences in general position determine a planar homography up to scale; lens distortion and curved paper require other models. Interleave neighboring logical symbols to disperse local damage, but retain mapping and block identity. A bootstrap header must be readable before selecting payload alphabet and ECC parameters.

    MAP(bits, layout):
        validate layout and capacity
        encode protected header and ECC externally
        convert bit blocks to alphabet digits
        place digits in declared traversal order
        render reserved locators and calibration
        return image
    RECOVER(image):
        locate candidate markers and estimate geometry
        rectify and validate grid/header
        calibrate from known patches
        for each data cell:
            extract feature; classify or mark erasure
        reverse traversal and radix mapping
        pass symbols and erasures to ECC and integrity verification

This is conceptual, not an interoperable protocol. Fixed grid traversal O(N) time; template classification O(N M d) for d-dimensional diagonal-distance features, full covariance can cost O(N M d²). Localization and resampling costs depend on image size and method.

## 7. Reliable density / 可靠密度
Use measured transition matrix and mutual information from T002. If two candidate layouts have equal usable cell count, binary p=0.01 yields 0.9192 bit/cell; four-state symmetric p=0.10 yields 1.3725. But if color needs pitch 0.7 mm vs binary 0.5 mm, ideal asymptotic density before overhead is 1.3725/0.49≈2.80 vs 0.9192/0.25≈3.68 bit/mm². Higher states can lose to smaller robust cells. Do not multiply Shannon capacity by ECC rate again as though both represent the same loss; compare actual code rate to capacity, then subtract distinct framing costs.

Optimize measured net payload / total area subject to whole-message recovery probability ≥ target under declared conditions. Use exact byte equality, not semantic equivalence.

## 8. Experimental design / 实验计划
Compare tiled QR, binary custom grid, grayscale and color first; shape/texture later. Match total area, payload, paper, printer and camera conditions. Vary pitch (e.g. 0.3/0.5/0.7/1 mm), lighting, tilt, distance, screenshot resizing and JPEG. Randomize payloads and trial order; independent prints/captures, record locator failures separately. Report confusion matrix, erasure rate, spatial correlation, exact recovery with confidence intervals, net bytes/cm² and latency. Use held-out trials. For 100 independent successes and zero failures, one-sided 95% exact lower bound is 0.05^(1/100)≈0.9705, not 100% guaranteed. No measurements yet.

Research questions: which alphabet and pitch maximize reliable density? Can calibration reduce color confusion? How much locator overhead is justified? How does burst damage affect interleaving? Can ordinary multimodal AI read visible labels while a deterministic decoder recovers payload? Never assume AI directly decodes arbitrary matrices.

## References / 来源核查
- [DENSO WAVE QR version and capacity](https://www.qrcode.com/en/about/version.html), opened 2026-12-12: versions 1–40, grid sizes 21–177, capacity depends on mode and correction level. This is manufacturer guidance, not full ISO text.
- [JAB Code official repository](https://github.com/jabcode/jabcode), opened 2026-12-12: color matrix, primary/secondary symbols, finder patterns; links ISO/IEC 23634:2022. Full ISO standard not inspected.
- Hartley and Zisserman, Multiple View Geometry in Computer Vision, 2nd ed., 2004 — textbook pointer, not reopened.
- Shannon (1948), see [T002](T002-shannon-channel-capacity.md) — foundational pointer, not reopened in this revision.

Mathematical models, examples and pseudocode are explanatory constructions. No patent or novelty claim.
