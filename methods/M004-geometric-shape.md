# M004 — Geometric shape / 几何形状编码

Status: experimental candidate. Uses shape rather than luminance level or hue as symbol. Builds on T004,T008,T009 and M001.

## 1. Prior art / 已有技术
QR uses geometric finder patterns, but binary data modules differ from a shape alphabet. Hu's moment invariants (1962, DOI 10.1109/TIT.1962.1057692) are established shape recognition tools; OpenCV historical documentation lists seven invariants and warns raster resolution affects invariance. Shape-coded data precedents to investigate include Microsoft High Capacity Color Barcode (colored triangles) and glyph-based data encoding; these are bibliographic leads only, not inspected here. No novelty claim.

## 2. Geometry and moments / 几何矩
For binary foreground mask f(x,y), raw moment m_pq=∫∫x^p y^q f dxdy (discrete sum for pixels). Area m00; centroid (m10/m00,m01/m00) if area>0. Central moment μpq=∫∫(x−xc)^p(y−yc)^q f dxdy. Translation cancels by substitution. Under uniform scale a, μpq scales by a^(p+q+2), m00 by a²; normalized ηpq=μpq/m00^(1+(p+q)/2) cancels scale. For covariance-like matrix C=[[μ20,μ11],[μ11,μ02]]/m00, rotation gives R C R^T; trace/determinant/eigenvalues invariant. Principal orientation θ=.5 atan2(2μ11,μ20−μ02), undefined for isotropic C. Eccentricity sqrt(1−λmin/λmax), λmax>0.
Hu invariants first two: h1=η20+η02; h2=(η20−η02)²+4η11². Trace and squared eigenvalue difference explain rotation invariance. Higher-order examples h3=(η30−3η12)²+(3η21−η03)² and h4=(η30+η12)²+(η21+η03)²; complete seven in cited documentation, seventh changes sign under reflection. Not invariant to arbitrary perspective, anisotropic scaling, clipping or discrete sampling. Use rectification first.
Hand example filled square side a centered at origin: m00=a², μ20=μ02=a⁴/12, μ11=0; h1=1/6,h2=0. Disk radius r: m00=πr², μ20=μ02=πr⁴/4; h1=1/(2π)≈.15915,h2=0. Their h1 difference is only .00751: moments alone may not separate small shapes reliably. Compactness 4πA/P² gives square π/4, disk1; perimeter estimator biased by pixelation.

## 3. Topology / 拓扑不变量
For planar foreground, β0=connected components, β1=holes, Euler characteristic χ=β0−β1. Under homeomorphism these are invariant, not under blur/thresholding. Disk (1,0,1), annulus (1,1,0), two separated disks (2,0,2). Euler alone not unique: two components with one hole also χ=1. Digital convention: foreground 8-connected, background 4-connected; count background components not touching cell boundary as holes. Pad white border before counting. Compare alternate connectivity only as explicit variant. A one-pixel bridge can merge components; a filled hole can destroy topology. Measure persistence over threshold sweep, not assume exact invariance. Reject empty/clipped masks.

## 4. Shape alphabet and layout / 形状字母表
Reuse L0 quiet zone, binary markers, timing, header slots. H0 extension method ID4,b=2,ECC profile1; legacy reader rejects unknown ID. Each data cell is a white square with black shape in normalized coordinates x,y∈[−.5,.5] centered at zero; no orientation information in baseline. S4 natural labels:
00 disk x²+y²≤.30²;
01 square max(|x|,|y|)≤.27;
10 annulus .16²≤x²+y²≤.34²;
11 two disks centered (−.19,0),(.19,0), radius .13.
Two disks horizontal in canonical grid; rotation-invariant descriptors may ignore orientation, template uses rectified orientation. Shapes have different ink coverage (disk .2827, square .2916, ring .2827, pair .1062); measure coverage confound and compare equal-area variants separately. White guard ≥.16 cell each side for largest extent .34. Bottom pilot row cycles four templates; all binary structures remain unchanged. Unused cells white. Render vector or supersampled raster with area antialiasing; define pixel-center coordinate convention and record rasterizer. No fixed golden raster until resolution and rounding frozen.
Example 0xB4→10 11 01 00→ring,pair,square,disk. Same bit grouping, RS frame and interleaving as M001/M002; no extra subcell overhead beyond guard inside each cell. A future S8 alphabet requires explicit revision and separability tests; not specified as interoperable.

## 5. Recognition / 算法
Baseline rectify grid, sample full cell (not only central intensity), normalize black/white using pilots, compare grayscale patch to templates rendered at observed resolution and estimated blur. Template score normalized squared error min over bounded translation/scale nuisance grid; avoid arbitrary warp that collapses classes. For binary masks compute area, centroid, normalized moments, compactness, β0,β1,χ, eigenvalue ratio. Combine standardized features with regularized covariance or trained classifier; compare template-only, feature-only, combined. Topology mismatch is a soft penalty unless stability demonstrated. Thresholds fixed on training data; low confidence → erasure.
    ENCODE(payload,G):
        validate capacity; construct M001 frame and RS/interleave
        draw binary header method4 and cyclic shape pilots
        group bits in pairs; draw S4 shapes in row-major cells
    DECODE(image):
        locate and rectify using binary structures
        validate header and sample pilots
        estimate contrast, local sampling and blur
        for each used cell:
            sample full patch with antialiasing
            compute template scores and/or shape features
            choose best class or erase if uncertain
        map labels to bits; propagate byte erasures
        inverse interleave, RS decode, verify hash and padding
        return bytes or failure
Template complexity O(D M K q²) for q×q patches and K nuisance transforms; feature extraction O(D q²) plus contour processing. Reject unbounded search.

## 6. Error and capacity / 误差与容量
For Gaussian PSF σ in cell units, MTF(f)=exp(−2π²σ² f²). At σ=.1,f=5 cycles/cell, MTF≈.0072: fine features nearly vanish. Ring stroke .18 cell, hole diameter .32; pair gap .12 cell. At 4 px/cell gap=.48px, at 16 px/cell=1.92px; neither guarantees separation. Local minimum Jacobian scale from T009 sets worst directional samples/cell. Require empirical resolution gate, not a universal pixel threshold. Blur may turn ring into disk, pair into single blob, square into rounded disk. Estimate confusion and correlated errors; propagate uncertain symbols as byte erasures. Compare topology stability across thresholds and neighbor patterns.
At G=192,D=30976,b=2,J=30,B=6658 bytes per 100 cm², same nominal capacity as C4/M002 four-level. If shape requires twice pitch of binary, ideal raw density ratio 2/4=.5; at equal physical area G must decrease. At G=96, total N=104, pitch≈.962mm, D=6400,J=6,B=1306. Capacity is not measured performance.

## 7. Experiments / 可重复实验
Compare S4 with M001/M002/C4 at matched area and payload; vary 2,4,8,16,32 px/cell, blur, threshold, angle, local scale, ink spread and JPEG. Test rotation after rectification, shape feature ablation, equal-area variant and topology stability. Record per-class confusion, component/hole counts, feature distributions, exact recovery, failure stage, latency. Use independent print/capture clusters and held-out thresholds. See shared pilot. No experiments executed.
