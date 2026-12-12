# T008 — Image sampling and optical resolution / 数字图像采样与光学分辨率

Status: theoretical tutorial; no measured printer or phone performance. Prerequisite T004.

## 1. Continuous and discrete images / 连续与离散
A printed reflectance pattern f(x,y) becomes irradiance through illumination and optics. A sensor integrates over finite pixel areas, samples, adds noise and quantizes. Pixel count is not optical resolution. Distinguish object-plane mm, sensor-plane mm, pixels, dots/inch, cycles/mm and line pairs/mm (one pair is one cycle).

## 2. Fourier analysis / 傅里叶分析
Using frequency in cycles per unit:
$$F(u,v)=\iint f(x,y)e^{-2\pi i(ux+vy)}dxdy.$$
The inverse changes the sign in the exponent. For discrete N×M samples:
$$F[k,l]=\sum_{n=0}^{N-1}\sum_{m=0}^{M-1}f[n,m]e^{-2\pi i(kn/N+lm/M)}.$$
Inverse divides by NM. Orthogonality follows from the finite geometric sum of roots of unity, zero unless frequency indices coincide modulo dimension. A 1D example [1,0,1,0] gives DFT [2,0,2,0]; DC is mean ×4, bin 2 is Nyquist. A square wave contains odd harmonics, so preserving its fundamental does not preserve sharp edges. FFT reduces 1D DFT cost from O(N²) to O(N log N) for suitable factorizations.

## 3. Sampling theorem / 采样定理
Sampling with spacing Δ multiplies continuous signal by a Dirac comb. Fourier transform of the comb is a comb with spacing 1/Δ and scale 1/Δ; convolution in frequency yields
$$F_s(u)=\frac1\Delta\sum_{k\in\mathbb Z}F(u-k/\Delta).$$
For bandlimited F supported within |u|≤B, replicas do not overlap when sampling frequency fs=1/Δ>2B. Ideal low-pass reconstruction then gives sinc interpolation. Equality at Nyquist needs boundary qualifications; real printed edges are not bandlimited. In 2D, rectangular sampling produces replicas at (k/Δx,l/Δy); avoid overlap in both dimensions. Example fs=10 samples/mm, a 7 cycles/mm cosine aliases to 3 cycles/mm because cos(2π7n/10)=cos(2π3n/10). No postprocessing can uniquely distinguish those samples without prior information. Anti-alias filtering before downsampling is essential.

## 4. PSF and convolution / 点扩散函数
Under linear shift-invariant incoherent imaging, point spread function h is response to a point; normalized integral=1. Superposition gives
$$g(x,y)=(f*h)(x,y)=\iint f(a,b)h(x-a,y-b)dadb.$$
Substitute into Fourier integral, change variables, obtain G=FH (convolution theorem). OTF=H/H(0), MTF=|OTF|, phase transfer=arg(OTF). For a sinusoid, contrast C=(Imax−Imin)/(Imax+Imin); MTF is output/input modulation under linear conditions. Cascaded LSI stages multiply OTFs when expressed in the same coordinate system. Nonlinear sharpening, clipping, demosaicing and spatially varying blur violate the simple model.

## 5. Gaussian and diffraction / 模糊与衍射
For normalized Gaussian PSF with standard deviation σ, completing the square (or differentiating its Fourier integral) yields
$$MTF(f)=e^{-2\pi^2\sigma^2 f^2}.$$
MTF50= sqrt(ln 2)/(sqrt(2)πσ). Example σ=0.10 mm, alternating 0.5 mm cells have fundamental 1 cycle/mm; MTF≈0.821. At pitch 0.2 mm, f=2.5 cycles/mm, MTF≈0.291. This is illustrative, not a measured PSF. For rectangular pixel aperture width a, integration gives sinc(af)=sin(πaf)/(πaf); its magnitude multiplies optical MTF before sampling.

Ideal incoherent circular pupil cutoff in image plane fc=1/(λ F#) (paraxial, air). Normalized frequency ρ=f/fc, MTF=(2/π)[acos ρ−ρ sqrt(1−ρ²)] for 0≤ρ≤1, zero above. This follows from normalized overlap area of two shifted pupil disks. Airy first-zero radius≈1.22 λ F#. At λ=0.55 µm and F#=2, radius≈1.34 µm, cutoff≈909 cycles/mm; actual aberrations, focus, sensor and processing reduce performance. Convert image-plane frequencies to object-plane using magnification before comparing.

## 6. Print and phone / 打印与手机
Printer addressable dot spacing=25.4/DPI mm. 300 dpi →0.0847 mm; 0.5 mm cell spans 5.91 dots, 0.2 mm spans 2.36. Ink spread, halftoning, paper and color registration mean DPI is not effective resolution. A 100 mm print spanning 1200 captured pixels gives 12 px/mm, 6 px per 0.5 mm cell. At 60° tilt, weak-perspective foreshortening gives about 3 px along compressed axis; real perspective varies across image. Rectification cannot restore absent samples. Pinhole approximation projected width in pixels=f_px W/Z for frontal object at distance Z; use calibrated focal length in pixels, not advertised megapixels. Motion blur length≈image velocity × exposure duration; uniform linear blur has sinc MTF along motion. JPEG, chroma subsampling, rescaling, autofocus, glare and shadows introduce further losses. Screenshots avoid optics but not resizing or compression.

## 7. Noise and inverse problems / 噪声与逆问题
Shot noise approximately Poisson in photon counts (variance equals mean), read noise often approximated Gaussian, quantization step Δq has variance Δq²/12 only under uniform independent error assumption. For equal-prior scalar Gaussian classes separated by contrast ΔI with common σn, midpoint error Q(ΔI/(2σn)). Blur reduces ΔI and may correlate errors. Direct inverse filtering Fhat=G/H amplifies noise near zeros. Wiener estimate H*G/(|H|²+Sn/Sf) under stationary uncorrelated signal/noise model trades bias and variance. No recovery guarantee for lost frequencies.

## 8. Measure MTF / 测量方法
Slanted-edge approach: capture a high-contrast slightly tilted straight edge; estimate edge line; project pixels to signed perpendicular distance; bin to oversampled edge spread function ESF; differentiate to line spread function LSF; window and Fourier transform; normalize DC to obtain MTF. Differentiation amplifies noise; finite difference, binning and window bias require corrections for standardized measurements. Use linear intensity (avoid gamma), avoid clipping, record sharpening and raw/JPEG. This is a teaching algorithm, not ISO 12233 compliance.

    ESTIMATE_MTF(image, edge_roi):
        linearize intensities; reject clipped/invalid ROI
        fit edge line robustly
        bin intensity by signed distance in calibrated units
        estimate ESF; differentiate to LSF
        window LSF; FFT; normalize magnitude at zero
        return frequency axis, MTF, settings and uncertainty

Simulation pseudocode:
    render known symbols at fine grid
    apply geometric warp, blur, pixel integration
    downsample, add declared noise, quantize/compress
    decode with same algorithm as physical tests
    compare exact bytes and record failure
Use padding for convolution to avoid unintended circular wrap. Simulated results cannot replace physical measurements.

## 9. VisualData experiments / 实验
Use existing phone and printer; no new hardware assumed. Print calibrated ruler, slanted edges and randomized binary/color cells at 0.2/0.3/0.5/0.7/1 mm. Record actual scale, printer mode, paper, camera, exposure, distance, angle, illumination, processing and original image dimensions. Capture repeated independent trials; include screenshots and JPEG separately. Measure pixels/cell across field, MTF50 in object cycles/mm, contrast, confusion matrices, spatial error correlation, locator failures, exact payload recovery and net bytes/cm². Compare matched area and held-out trials. Choose pitch based on reliability target and confidence interval, not an arbitrary universal pixels/cell threshold. Research: does MTF at cell fundamental predict recovery? Does color need larger pitch? Can local adaptive sampling improve density? No measurements yet.

## References / 来源核查
- Steven W. Smith, The Scientist and Engineer's Guide to DSP, [Sampling theorem](https://www.dspguide.com/ch3/2.htm), opened 2026-12-12; chapter page and book index accessed.
- Edmund Optics, [Introduction to MTF](https://www.edmundoptics.com/knowledge-center/application-notes/optics/introduction-to-modulation-transfer-function/), opened 2026-12-12; contrast, spatial frequency and optical MTF background.
- J. W. Goodman, Introduction to Fourier Optics, 4th ed., 2017; ISO 12233 (electronic still-picture imaging resolution), bibliographic pointers, not inspected.
Derivations, numerical examples and experimental design are independently written; no standardized measurement or device benchmark claimed.
