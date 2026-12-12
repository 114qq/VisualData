# M007 — Color–geometry hybrid / 颜色与几何混合编码

Experimental design, not a standard. Dependencies M001,M003,M004,T001,T002,T008–T010.

## 1. Prior art / 已有技术
Parikh and Jancke (WACV 2008, DOI 10.1109/WACV.2008.4544033) studied localization and segmentation of Microsoft's HCCB in camera images. A 2010 Advances in Computers chapter describes colored triangular symbols. This establishes related color/geometry practice, not necessarily independent shape labels. JAB uses multicolor modules (M003). No claim that the Cartesian alphabet below is novel. See references audit.

## 2. Joint symbol space / 联合符号空间
Let C∈{0,1,2,3} be color, S∈{0,1,2,3} shape. X=(C,S) in Cartesian product, label j=4C+S, four bits. For p_cs, marginals p_c=Σ_s p_cs, p_s=Σ_c p_cs; conditional p(s|c)=p_cs/p_c when positive. H(C,S)=−Σ p_cs log2 p_cs=H(C)+H(S|C), by expanding log p_cs=log p_c+log p(s|c). I(C;S)=Σ p_cs log2[p_cs/(p_c p_s)]=H(C)+H(S)−H(C,S)≥0 by KL inequality. Zero terms contribute zero. Uniform independent labels give 4 bits; if S=C uniformly, only 2 bits. These are source entropies, not channel capacity.
Hand example binary C,S with joint probabilities [[.4,.1],[.1,.4]]: marginals .5 each, H(C,S)=1+h2(.2)=1.721928, I=.278072 bit. Distinguish dependence of input labels from dependence of observation errors.
For measured joint channel W(y|x), including erasure output, p(y)=Σ p(x)W(y|x), I(X;Y)=Σ p(x)W(y|x)log2(W(y|x)/p(y)). Chain I(C,S;Y)=I(C;Y)+I(S;Y|C). Estimate on held-out data with counts, uncertainty and finite-sample bias; do not sum marginal decoder information. For independent uniform binary inputs and independent BSC errors .1 and .2, I=2−h2(.1)−h2(.2)=.809076 bits. If color and shape correctness probabilities .95,.90, joint success is bounded by .85..90; independence gives .855. Shared blur may correlate errors. Channel capacity maximizes over input distribution only under declared memoryless model; physical exact recovery needs ECC and frame tests.

## 3. Physical model and fusion / 特征融合
Linear-light patch P_cs(x)=W+(K_c−W)m_s(x), W white, K_c linearized sRGB color, m_s binary mask from M004. Observed patch Y=Q(A[h*P_cs]+d+n) with illumination/camera matrix A, PSF h, offset d, noise n, nonlinear processing Q. Shape changes ink area and color mixing; whole-cell mean W+a_s(K_c−W) is confounded. Example pair area .1062 versus disk .2827: identical ink gives different mean. Estimate foreground using distance from calibrated white in observed color space; use robust interior color and shape mask; reject empty or unresolved interiors. Yellow may have weak luminance contrast, so grayscale segmentation alone is not reliable.
Feature vector z=[color prototype coordinates, area, normalized moments, topology, template scores]. Standardize on training set; compare early fusion (concatenation), late fusion (weighted calibrated log likelihoods), joint template classification. For class j Gaussian model score d_j=(z−μ_j)^T Σ_j^-1(z−μ_j)+log det Σ_j−2log p_j; follows from −2 log likelihood up to constant. Use pooled shrinkage covariance as baseline; class-specific covariance requires enough independent samples. If conditional independence holds, log p(z_c,z_s|j)=log p(z_c|j)+log p(z_s|j); otherwise joint model or calibrated discriminative classifier. Never assume independence merely because features have different names. Joint template compare linear RGB patches after calibrated PSF and bounded translation; normalize noise by channel. Reject small best/second margin or large residual; partial bit confidence optional future variant, baseline erases whole symbol. Complexity O(D M q² K) templates, O(D M d²) full covariance scoring, d feature dimension.

## 4. Alphabet and layout / 字母表
H0 method7,b=4,profile1. Reuse L0 binary locators, timing, header, quiet zone. Color C4 exactly M003: blue,green,magenta,yellow. Shape S4 exactly M004: disk,square,annulus,pair. Render colored foreground on white, no black outline. Natural label color high two bits, shape low two. Example 0xB4→1011,0100→magenta pair, green disk. Pilot row cycles all 16 labels; at G64 only 3 repeats per class, insufficient for covariance training; use offline training and pooled covariance, pilots for adaptation. White and black references from binary structures. No silent palette or geometry changes; alternative palette/outline needs new variant. Unused cells white. Render linear-light area coverage then sRGB transfer. Legacy readers reject unknown ID.

## 5. Algorithms / 伪代码
    ENCODE(payload,G):
        validate method7,b4,profile1 and capacity
        frame and RS encode/interleave as M001
        draw L0 binary structures and cyclic joint pilots
        for each nibble j: render C[j div 4], S[j mod 4]
    DECODE(image):
        locate, rectify, validate H0
        estimate local sampling, white/black and joint pilot residuals
        reject inadequate calibration
        for each used cell:
            sample full RGB patch; compute color and shape features
            score all 16 labels using frozen classifier
            choose best or erase by calibrated margin/residual
        map nibbles to bytes; propagate erasures
        inverse interleave; RS decode; verify hash and padding
        return exact bytes or explicit failure

## 6. Capacity and error / 容量
D=(G−16)^2,J=floor(4D/2040),B=223J−32. At G192, N200, 100mm square, D30976,J60,B13348 bytes (133.48 B/cm²); G96,D6400,J12,B2644. At G192 C4/S4 each B6658. Equal pitch assumption is not evidence; if hybrid pitch doubles relative to binary, ideal raw density ratio 4/4=1 before overhead. Compare color-only C4/C8, shape S4, joint H16, QR/JAB. Gray copying can destroy color labels; no partial payload recovery in H16. RS per block 2e+v≤32, correlated symbol errors propagate to bytes; measure exact recovery rather than infer from average accuracy. Test equal-area shape variant separately to isolate color mixing.
See shared pilot. No experiments executed.
