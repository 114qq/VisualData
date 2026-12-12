# M002 — Multilevel grayscale / 多级灰度编码

Status: candidate research design, not novelty claim. Reuses M001 L0 geometry and binary header; T008 optics, T010 statistics.

## 1. Prior art / 已有技术
Multilevel 2-D barcodes for print-and-scan were studied by Koval and collaborators (2005 SPIE DOI 10.1117/12.586274; 2006 journal manuscript hosted by University of Geneva). The accessible manuscript figure shows printed/scanned multilevel symbols; halftoning and intersymbol interference are relevant. JAB Code uses color square modules and corner finders; it is a related multistate baseline, not a grayscale equivalent. Prior work rules out claiming multilevel grayscale itself as new. Full paper derivations and patent landscape not audited.

## 2. Symbol model / 符号模型
M=2^b, b∈{1,2,3,4}; nominal linear luminance levels l_j=j/(M−1), j=0..M−1. Real printer response f(l), illumination a, offset c, blur and quantization produce y=a f(l)+c+noise. Equal digital RGB values are not equal physical reflectance intervals; sRGB inverse transfer for normalized v is v/12.92 if v≤.04045, otherwise ((v+.055)/1.055)^2.4. Encode linear target using inverse of this relation for digital raster; print response still needs measurement. Do not assume gamma correction alone fixes halftoning or automatic exposure.

For equally spaced observed means μ_j with spacing Δ and iid Gaussian noise σ, equal priors, nearest-mean decision thresholds at midpoints. Interior error 2Q(Δ/(2σ)), endpoint error Q; average P_s=2(M−1)/M Q(Δ/(2σ)). Derivation: integrate Gaussian tails beyond adjacent boundaries and average. With total observed span R=.8, σ=.05: M=2 gives Q(8)≈6.22e−16; M=4 gives 1.5Q(2.6667)≈.00575; M=8 gives 1.75Q(1.1429)≈.221; M=16 gives 1.875Q(.5333)≈.557. These idealized examples omit blur, saturation and correlated errors. For unequal variances use likelihood p(y|j) with log variance term; priors from known mapping or uniform assumption. For measured confusion matrix P(jhat|j), mutual information I=Σ p(j)P(jhat|j) log2[P(jhat|j)/p(jhat)] including erasure output; not automatically Shannon capacity unless input optimized.

## 3. Layout and calibration / 空间布局
Reuse M001 L0 ring, markers, timing, header slots and CRC. Header method=2, alphabet bits b, ECC profile=1. Replace M001 calibration row G−8, indices 8..G−9 with cyclic levels j=(index−8) mod M; marker black/white remain unchanged. At G≥64 each level has ≥3 pilots even for M=16. Fit robust median μ_j and dispersion (MAD or repeated calibration); require ordered means and minimum separation threshold chosen on training data. Reject clipping or nonmonotonic response when ambiguous. Single bottom pilot row cannot estimate full spatial illumination: compare distributed pilot design L1 later, explicitly charge extra reserved cells. For L0 estimate black/white spatial gain from corner markers and timing where possible; compare global calibration with local correction. Do not assume a calibrated bottom row applies everywhere.

Mapping uses reflected Gray labels g(j)=j XOR (j>>1), invert by cumulative XOR of shifted bits. For four levels: dark 00, dark gray 01, light gray 11, white 10. Adjacent errors change one bit, but RS byte errors still count any changed byte. Example 0xB4=10 11 01 00 → level indices 3,2,1,0. For b=3, concatenate entire interleaved bitstream and group across byte boundaries; pad final group with zero bits, discard padding on decode. A cell erasure marks every byte intersecting its bit range. Gray mapping is optional research comparison against natural binary; L0 fixes Gray.

## 4. Algorithms / 编解码
J=floor(D b/2040), same protected frame and RS profile as M001. Write ceil(2040J/b) cells; unused cells white. For b=3 or other non-divisors of 8, track bit ranges exactly. Binary header bootstrap does not depend on grayscale calibration.
    ENCODE(payload,G,b):
        validate b, capacity and header; encode frame with M001 RS
        interleave bytes; group MSB-first bits into b-bit labels
        pad last group if needed; inverse Gray to level index
        render nominal levels and cyclic calibration; return image
    DECODE(image):
        locate/rectify using binary structures; decode binary header
        estimate observed means and noise from pilots
        reject unreliable calibration
        for each used data cell:
            estimate central intensity
            compute class likelihoods; choose maximum
            erase if confidence margin below frozen threshold
            map index to Gray bits
        trim padding; propagate erasures to intersecting bytes
        inverse interleave; RS decode; verify frame hash and padding
        return bytes or failure
Nearest mean O(MD), or ordered threshold binary search O(D log M); likelihood estimation and geometry separate. Soft likelihoods may support future soft decoding; baseline RS accepts hard symbols and erasures only.

## 5. Capacity comparison / 容量
At G=192, total 100 cm², D=30976, same ring and RS(255,223), 32-byte hash:
| M | bits/cell | J | net bytes | B/cm² |
|---|---:|---:|---:|---:|
| 2 | 1 | 15 | 3313 | 33.13 |
| 4 | 2 | 30 | 6658 | 66.58 |
| 8 | 3 | 45 | 10003 | 100.03 |
| 16 | 4 | 60 | 13348 | 133.48 |
These are exact layout arithmetic, not demonstrated capacities. If M=4 needs pitch √2 times binary pitch to achieve same reliability, ideal raw area gain disappears (2/s4²=1/s2²); overhead and ECC can shift crossover. Compare both equal pitch and independently optimized pitch at matched reliability.

## 6. Error analysis and experiments / 误差与实验
Measure per-level means, variance, clipping, confusion matrix, adjacent vs nonadjacent errors, spatial correlation, byte erasure rate and exact payload recovery. Sweep M=2,4,8,16; G as M001; global vs local calibration; natural vs Gray mapping as separately identified variant; thresholds selected on training captures only. Include digital PNG, screenshot scaling, JPEG, grayscale photocopy, printer halftoning and camera auto exposure. Use matched payload and area for recovery comparisons; separately find maximum supported payload at frozen reliability target. Calibration failure is failure, not excluded data. For pilot use uniform random symbols plus structured patterns to expose neighbor interference. Test held-out printer/phone when available; if only one device, state scope. Hypotheses: M=4 may improve net density under favorable conditions; higher M may require larger cells or more parity; distributed pilots may improve illumination robustness at cost of area. No measured winner.

## 7. References / 参考资料
See references/README.md for source access scope. Internal T002, T004, T007–T010. The numerical Gaussian model is independently derived; no published performance values imported.
