# M005 — Orientation and rotation / 方向与旋转编码

Experimental candidate; dependencies M001, M004, T008–T010. No novelty or measured performance claim.

## 1. Prior art / 已有技术
Xerox self-clocking glyph codes already encode bits using slanted marks (US5449896A; BMVC 2002 camera reader paper, figure 1). The latter describes RS and synchronization as well. Thus orientation coding is established prior art. Dalal and Triggs (CVPR 2005) study gradient histograms for human detection, not data recovery. Their results cannot be transferred as barcode performance. See source audit.

## 2. Rotation mathematics / 旋转数学
Use canonical cell coordinates x right, y down; positive angles clockwise visually. R(θ)=[[cosθ,−sinθ],[sinθ,cosθ]]. RᵀR=I, det R=1; multiplying gives R(α)R(β)=R(α+β), inverse R(−θ). SO(2) is the continuous rotation group; rotations by 2πj/M form cyclic subgroup C_M. An undirected bar is invariant under π rotation, so its orientation lives in SO(2)/C2, with M distinct axes θ_j=jπ/M. Directed arrows instead use 2π/M; polarity must survive capture. Never confuse these alphabets.
Hand example R(π/4)(1,0)=(√2/2,√2/2). Circular axial distance dπ(a,b)=min(|a−b| mod π, π−(|a−b| mod π)). 175° and 5° differ by 10°, not 170°. Average axes using half arg Σw exp(2iθ); near-zero resultant means ambiguous. Global rotation must be removed by L0 markers; without reference a common rotation permutes labels. Under local affine map A, tangent t becomes At; gradient transforms A^-T g. Rectify first; residual anisotropy is not merely an angle offset.

## 3. Structure tensor / 结构张量
For linear intensity I, central differences gx=(I(x+1,y)−I(x−1,y))/2, gy similarly. Smooth before derivatives if needed. J=Σw [[gx²,gxgy],[gxgy,gy²]], nonnegative weights normalized to sum1. For unit vector u, uᵀJu=Σw(u·g)²≥0. Eigenvalues λ±=(Jxx+Jyy±sqrt((Jxx−Jyy)²+4Jxy²))/2. Maximizing directional gradient energy yields normal angle φ=.5 atan2(2Jxy,Jxx−Jyy); bar tangent θ=(φ+π/2) mod π. Coherence c=(λ+−λ−)/(λ++λ−+ε). Reject low energy or coherence; short bars have end edges that bias tensor. Example J=[[5,4],[4,5]] gives λ+=9,λ−=1,φ=45°, tangent135°, c≈.8. Foreground covariance from M004 instead gives tangent directly; do not add 90° to that estimate.
HOG-inspired descriptor: gradient magnitude m=sqrt(gx²+gy²), axial angle atan2(gy,gx) mod π; vote m into adjacent circular bins with linear interpolation, normalize h/sqrt(Σh²+ε²). Use 8 or 16 bins, optionally spatial quadrants. Compare against templates, not claim full Dalal–Triggs descriptor. For directed symbols signed gradients alone do not guarantee polarity; use asymmetric template or third central moment. Baseline is axial only.

## 4. Alphabet and layout / 字母表与布局
Reuse M001 L0 quiet zone, markers, timing, header positions, RS profile1 and frame. H0 extension method ID5, b=1,2,3 for O2/O4/O8; old readers reject. M=2^b. In normalized cell x,y∈[−.5,.5], rotate coordinates (u,v)=R(−θ_j)(x,y). Black rectangle if |u|≤.32 and |v|≤.09, otherwise white. θ_j=jπ/M; label j natural binary MSB first. Equal ink area .1152, maximum radial extent sqrt(.32²+.09²)≈.3324, guard≥.1676. Pilot row cycles j=0..M−1, binary header unchanged. Unused cells white. Render with area antialiasing; record raster resolution. O2 uses 0/90°, not Xerox ±45°; alternate offset requires explicit variant. O4 0,45,90,135°; O8 step22.5°. Example 0xB4→10 11 01 00→90,135,45,0° in O4.

## 5. Algorithms / 伪代码
    ENCODE(payload,G,b):
        validate G,b,capacity and H0 method5
        frame, RS encode and interleave as M001
        group bits MSB first into b-bit labels; pad final group
        draw binary L0 structures and cyclic pilots
        render rotated rectangle for each label row-major
    DECODE(image):
        locate and rectify; validate binary header
        estimate pilot contrast, residual angle and blur
        for each used cell:
            sample full patch; estimate tensor and foreground covariance
            compare axial distance or bounded template/HOG scores
            reject weak energy, coherence or ambiguous score
            output label or erasure
        trim padding; mark every byte intersecting erased cell
        inverse interleave; RS correct; verify hash and zero padding
        return exact payload or explicit failure
Template baseline minimizes normalized squared error over bounded translation and blur, never free rotation across classes. Pilot offset via doubled-angle mean of observed minus known angles; reject low resultant. Tensor/HOG O(Dq²), template O(DMq²K) for q×q samples and K nuisance settings. Thresholds frozen after training.

## 6. Error and capacity / 误差与容量
With independent Gaussian angular error σθ and nearest-axis decision, unwrapped approximation Ps≈2Q(π/(2Mσθ)); exact wrapped probability integrates normal density over correct intervals centered at integer multiples of π. At σθ=5°, O4 threshold22.5° gives ≈6.8e−6; O8 threshold11.25° gives ≈.02445. At residual bias δ, approximate error Q((a−δ)/σ)+Q((a+δ)/σ), a=π/(2M). Not measured rates; errors correlated by geometry. At 4 px/cell bar width .72px; at 16 px/cell 2.88px. Subpixel phase, aliasing and ink spread matter.
D=(G−16)², J=floor(Db/2040), B=223J−32. At G192 and 100mm square O2/O4/O8: 3313/6658/10003 bytes. At G96 O4:1306 bytes; O8:1975 bytes. No compression. Compare at equal area and independently optimized pitch, not just equal symbol count. See pilot.
