# M006 — Spatial texture / 空间纹理编码

Experimental candidate; dependencies M001, M005, T008–T010. No novelty claim.

## 1. Prior art / 已有技术
DataGlyphs can appear as uniform texture while carrying data (BMVC 2002 excerpt); this is orientation-based precedent, not identical to frequency alphabet. Daugman 1985 derives joint space/frequency/orientation resolution limits; Turner 1986 studies Gabor texture discrimination. Neither demonstrates this candidate's print-camera recovery. Frequency-domain watermarking and printed frequency-coded barcodes remain prior-art search leads, not audited. Visible self-contained symbols are the goal, not hidden watermarking.

## 2. Fourier mathematics / 二维傅里叶分析
Continuous F(u,v)=∫∫I(x,y)exp(−2πi(ux+vy))dxdy, inverse with positive exponent. For q×q samples I[m,n], x=n/q,y=m/q, DFT F[k,l]=Σ_m Σ_n I[m,n]exp(−2πi(kn+lm)/q), inverse divides by q². Signed bins wrap modulo q. Orthogonality follows from geometric sum Σ exp(2πi kn/q)=0 unless k divisible by q, then q. Parseval Σ|I|²=(1/q²)Σ|F|². Real images have conjugate symmetry F[−k,−l]=conj F[k,l].
For I=.5+.4cos(2π(ux+vy)+φ), ideal integer-bin periodic samples give DC .5q² and conjugate peaks .2q² exp(±iφ), if bins distinct and not DC/Nyquist. Example q=8,u=2,v=0,φ=0: F[0,0]=32,F[2,0]=F[6,0]=12.8, other bins zero (no window). Spatial frequency magnitude sqrt(u²+v²) cycles/cell, normal angle atan2(v,u); stripe tangent normal+90°. At pitch .5mm, 2 cycles/cell=4 cycles/mm. Translation changes phase not ideal Fourier magnitude; rotation rotates spectrum; scale changes frequency inversely. Finite window and cropping break exact invariance.
Nyquist requires |u|,|v|<q/2 for axis-aligned uniform samples; equality ambiguous. q>2max component is necessary for ideal sinusoid, not sufficient after windowing, perspective and blur. Rectification cannot restore lost samples. Gaussian PSF MTF=exp(−2π²σ²(u²+v²)); σ=.1 cell, (2,0) gives .454, (3,3) gives .0286. Frequency gain is not capacity gain.

## 3. Gabor filters / Gabor滤波
Complex kernel g(x,y)=exp(−(x'²+γ²y'²)/(2σg²)) exp(2πif x'), x'=x cosθ+y sinθ,y'=−x sinθ+y cosθ. θ is frequency normal. Real/imaginary quadrature response magnitude sqrt(Re²+Im²) reduces phase sensitivity, not exactly invariant with finite window. For isotropic envelope Fourier transform is proportional to exp(−2π²σg²||ν−ν0||²), by Gaussian transform and modulation shift. Spatial std σg, frequency std 1/(2πσg), product 1/(2π) for amplitude profiles. Energy-density convention gives 1/(4π); distinguish conventions. Small windows broaden spectral peaks, large windows mix adjacent cells. Subtract sampled kernel mean, normalize L2, compare responses at candidate frequencies. Also compare DFT peak energy, normalized template correlation and local gradient energy. Gabor feature is a detector, not an encoding protocol.

## 4. Alphabet and layout / 纹理字母表
Reuse L0 binary structures and frame; H0 method6,b=2 or3, ECC profile1. Canonical x,y∈[−.5,.5]. Define w(x,y)=cos²(πx)cos²(πy) (zero at boundary). Linear luminance I=1−w(x,y)[.5+.4cos(2π(ux+vy))], range [.1,1]. White boundary limits intercell transitions but envelope creates shared spectral components. T4 natural labels 00,01,10,11 correspond to (2,0),(0,2),(2,2),(2,−2). T8 labels 000..111 use same first four then (3,0),(0,3),(3,3),(3,−3). Frequency magnitude differs for diagonals; compare equal-frequency variants separately. All labels phase0. Render linear luminance then sRGB transfer as M002; physical print response not assumed linear. Pilot row cycles alphabet; unused cells white. Example 0xB4 in T4→(2,2),(2,−2),(0,2),(2,0). No claim of frequency orthogonality after windowing.
Decode full patches in linearized intensity, subtract common envelope background using calibrated templates or remove mean and compare windowed spectral features. For each candidate template simulate observed sampling/PSF, normalize contrast; compare squared residual or normalized correlation. DFT detector sum conjugate peak energies in fixed neighborhoods, subtract common envelope baseline; overlapping neighborhoods require joint score or template comparison. Gabor bank σg=.15,.25 cell and γ=1 as training candidates; choose frozen variant, no silent format change. Phase-invariant score may discard useful information; compare fixed phase template.

## 5. Algorithms / 伪代码
    ENCODE(payload,G,b):
        validate H0 method6 and capacity
        frame, RS encode, interleave as M001
        group b bits; pad final group; render fixed texture labels
        draw binary locators, header, timing and cyclic pilots
    DECODE(image):
        locate/rectify; validate header
        estimate pilot contrast, local sampling and PSF
        for each used cell:
            sample full patch; normalize illumination
            compute DFT or Gabor features and template scores
            reject inadequate sampling or ambiguous class
            emit label or erasure
        trim padding; propagate erasures to intersecting bytes
        inverse interleave; RS correct; verify hash and padding
        return exact bytes or failure
FFT O(Dq² log q), direct filter bank O(DMq²) for one response per cell; dense convolution costs more. Bounded template nuisance search O(DMKq²). Record actual time and memory.

## 6. Capacity and error / 容量与误差
At G192,100mm square,D30976, T4 J30,B6658; T8 J45,B10003 bytes. At G96 T4 B1306,T8 B1975. Same arithmetic as O4/O8; finer texture may require larger pitch. For q=4, u=2 at Nyquist; q=6,u=3 likewise. q=8 satisfies ideal component bound for T8 but blur can erase high frequencies. JPEG block boundaries, chroma/luminance quantization, resampling, printer halftone moiré and phase errors cause correlated confusion. Estimate per-class energy, confusion incl erasure, mutual information, byte errors and exact recovery. Compare with O4/O8, M001–M004, QR at matched conditions. No physical result.

## 7. Comparison / 候选比较
Orientation bars use one coarse elongated feature, texture uses several cycles; texture may be more phase robust with magnitude features but demands bandwidth. Both can be monochrome; neither guarantees photocopy survival. O4/T4 have same nominal bits; choose by measured density at frozen reliability. Hybrid orientation+frequency is already T8's alphabet; do not double count dependent features. Future M007/M008 should measure joint confusion rather than multiply nominal capacities.
