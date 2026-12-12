# M003 — Multistate color / 多状态颜色编码

Status: experimental candidate, not a standard. Builds on M001/M002 and T004,T008–T010.

## 1. Prior art / 已有技术
JAB Code is standardized by ISO/IEC 23634:2022; the IEC catalog confirms structure, ECC and decoding scope. BSI TR-03137 Part 2 Annex F describes four-color and RGB cube palettes and larger alphabets. Bugert, Heeger and Berchtold (2024) report printer calibration experiments for smartphone JAB reading; their abstract identifies RGB-to-CMYK conversion and color separation as problems. Our palette optimization is therefore a comparative research question, not a novelty claim. See source audit.

## 2. Color mathematics / 色彩数学
RGB triples are device/encoding dependent. For normalized sRGB component v, linear light c=v/12.92 if v≤0.04045, otherwise c=((v+0.055)/1.055)^2.4. Inverse v=12.92c for c≤0.0031308, otherwise 1.055c^(1/2.4)−0.055. Example v=.5 gives c≈.214; averaging gamma-coded pixels is not linear radiometric averaging.
For linear sRGB, XYZ (D65, Ywhite=1) = A RGB with rows:
    .4124564 .3575761 .1804375
    .2126729 .7151522 .0721750
    .0193339 .1191920 .9503041
Use one declared white point throughout. For D65 Lab use Xn=.95047, Yn=1, Zn=1.08883; CSS Lab instead uses D50 after Bradford adaptation. For conversion between white points, Bradford adaptation is B^-1 diag((B Wdst)/(B Wsrc)) B XYZ, componentwise division, with B rows (.8951,.2664,−.1614), (−.7502,1.7135,.0367), (.0389,−.0685,1.0296). This is an approximate chromatic adaptation model, not camera calibration.
Let δ=6/29; f(t)=t^(1/3) for t>δ³, else t/(3δ²)+4/29. Then L*=116f(Y/Yn)−16, a*=500[f(X/Xn)−f(Y/Yn)], b*=200[f(Y/Yn)−f(Z/Zn)]. Linear branch matches value and derivative at δ³. Inverse f^-1(u)=u³ if u>δ, else 3δ²(u−4/29). Neutral XYZ=.214 W gives L*≈53.4,a*=b*=0. White gives (100,0,0).
Delta E76 = sqrt((ΔL*)²+(Δa*)²+(Δb*)²). Example (50,20,−10) vs (54,17,2): sqrt(16+9+144)=13. CIEDE2000 corrects lightness/chroma/hue nonuniformity: ΔE00²=(ΔL'/kL SL)²+(ΔC'/kC SC)²+(ΔH'/kH SH)²+RT(ΔC'/kC SC)(ΔH'/kH SH). Primed quantities and weights require the full published algorithm; use validated test vectors before implementing. It is not a guaranteed metric or camera error predictor. Reference Sharma et al. 2005 DOI 10.1002/col.20070, bibliographic pointer not inspected.

## 3. Physical channel / 光照与打印
For sensor channel k, linear response y_k(x)=g_k ∫ E(x,λ) R_j(λ) S_k(λ)dλ + offset + noise, with illuminant E, ink/paper reflectance R_j and sensor sensitivity S_k. Include spatial PSF, sampling, clipping, demosaicing, white balance, tone mapping and JPEG chroma subsampling. Different spectra can yield identical RGB (metamerism); RGB-to-CMYK gamut mapping can collapse palette distances. Screen and print are different channels. A diagonal gain model y=D c+d is only a local approximation. Example reference red channel .8 observed .4 with zero offset suggests gain .5, corrected .4/.5=.8; saturation cannot be undone.
Calibrate from known pilots in observed linearized RGB or camera-native feature space. Global affine fit Y≈X A (X rows [r,g,b,1]) by least squares/SVD; require rank4 and held-out residual checks. Four colors can fit exactly but cannot independently validate; repeated pilots estimate noise, not new color directions. Prefer direct observed prototypes for baseline; local gain interpolation from markers is experimental. Reject collapsed classes, clipping that destroys separation, or ambiguous header. Lab on uncalibrated camera RGB is only a feature transform, not measured CIE color.

## 4. Palette and classification / 调色板优化
Candidate C4 labels 00,01,10,11 map respectively to sRGB hex 0000FF,00FF00,FF00FF,FFFF00. C8 labels 000..111 map to RGB cube vertices with R,G,B bits in that order (000 black,001 blue,010 green,011 cyan,100 red,101 magenta,110 yellow,111 white). These are established palette ideas, not inventions. Render opaque tagged sRGB; no alpha or gradients. Compare C4/C8 with printer-specific optimized palette only under separate variant ID.
For class j estimate prototype μj and pooled covariance Σ with shrinkage Σλ=(1−λ)Σ+λ tr(Σ)/3 I+εI. Equal covariance and priors imply nearest Mahalanobis distance d²=(y−μj)^T Σλ^-1(y−μj); unequal priors subtract 2 ln pj. Derive by taking negative twice log Gaussian likelihood. For two equally likely classes with common covariance, projected separation d gives error Q(d/2). Example d=4 gives ≈2.275%; multiclass union bound sum over competing pair errors, not equality. Erase when best/second score margin too small or absolute residual too large. Estimate confusion matrix including erasure and mutual information as M002.
Optimize palette S of size M from printable candidates by max_S min_{channel z, i≠j} d_z(i,j), subject to gamut, ink and calibration constraints. Greedy farthest-point selection then swaps is a heuristic; validate on held-out devices. Compare RGB Euclidean, Lab ΔE76, ΔE00 and Mahalanobis; no assumption perceptual metric wins.

## 5. Layout and algorithms / 空间布局与伪代码
Reuse L0 geometry, quiet zone, binary markers/timing and header slots. H0 extension: method ID 3, b=2 or 3, ECC profile1; all other fields unchanged. Legacy readers reject unknown method. Bottom calibration row cycles palette indices from 0; remaining ring as M001. At G=64 at least six pilots per C8 class. Header binary bootstrap independent of color. Data row-major; group interleaved bits MSB first into b-bit natural labels, zero pad last group and trim on decode. Unused cells white. Profile1 frame/RS/hash exactly M001. Any erased cell marks all intersecting bytes. Palette variants require explicit new method/profile revision; never silently switch.
    ENCODE(payload,G,b):
        validate supported header and capacity
        frame, RS encode, interleave as M001
        draw binary structures and cyclic color pilots
        group bits, map natural label to fixed palette, render
    DECODE(image):
        locate, rectify, read binary header and validate
        sample pilots and data in declared feature space
        estimate prototypes and regularized covariance
        reject inadequate calibration
        classify each cell or erase by frozen thresholds
        reconstruct bitstream and byte erasures
        inverse interleave, RS decode, verify hash and padding
        return bytes or failure
Example 0xB4 in C4: 10 11 01 00 → magenta,yellow,green,blue. Mapping only, not complete codeword. Complexity O(DM) classification with fixed feature dimension; geometry separate.

## 6. Capacity / 容量
At G=192,N=200,100 mm square,D=30976, J=floor(Db/2040), B=223J−32. C4 J=30,B=6658; C8 J=45,B=10003 bytes. Equal to M002 at same b, not evidence of greater reliability. If distributed pilots consume P data cells, replace D by D−P. Example P=1024,C8 J=44,B=9780. At equal reliability compare independently optimized pitch, ECC and total area. Color-to-grayscale copying may destroy distinctions; no grayscale compatibility claim.

## 7. Research / 实验
Compare M001/M002/C4/C8 and JAB if independently available, same area/payload and capture conditions. Measure per-class covariance, confusion, min separation, calibration residual, clipping, JPEG chroma subsampling, byte errors/erasures, exact recovery and latency. Vary printer, paper, light spectrum, white balance, angle, pitch and neighboring colors. Test grayscale conversion as stress condition. Separate training and validation. See shared pilot. No experiments executed.
