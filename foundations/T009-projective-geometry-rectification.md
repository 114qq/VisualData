# T009 — Projective geometry and rectification / 透视投影与几何校正

Status: theoretical tutorial; no implementation benchmark. Prerequisites: T004, T008.

## 1. Linear algebra / 线性代数
A matrix maps vectors linearly: A(ax+by)=aAx+bAy. Rank is the dimension of its image; nullity is the dimension of its kernel, and rank+nullity equals the number of columns. An invertible square matrix has full rank. The Euclidean norm is sqrt(xᵀx); least squares minimizes ||Ax-b||². Differentiation gives AᵀAx=Aᵀb, but solving via QR or SVD avoids squaring the condition number.

For real A, diagonalize symmetric positive semidefinite AᵀA. Its orthonormal eigenvectors v_i have eigenvalues σ_i²≥0 because vᵀAᵀAv=||Av||². For σ_i>0, u_i=Av_i/σ_i are orthonormal; complete bases to obtain A=UΣVᵀ. Thus min_{||h||=1}||Ah||²=min Σσ_i²(v_iᵀh)²=σ_min², attained by the last right singular vector. For a wide matrix include the full right nullspace, not only thin SVD vectors. Example A=diag(3,1): singular values 3,1, minimizing unit vector (0,1). Condition number 3; near-zero singular values indicate sensitivity, not necessarily a valid geometric solution.

## 2. Homogeneous coordinates / 齐次坐标
Represent (x,y) by nonzero (x,y,1)ᵀ; scalar multiples represent the same point. Dehomogenize π(X,Y,W)=(X/W,Y/W) for W≠0. W=0 represents points at infinity. A line l=(a,b,c) satisfies lᵀp=0; cross products give line through two points or intersection of two lines. Parallel lines meet at infinity. A nonsingular 3×3 matrix H maps points p'~Hp and lines l'~H^{-T}l. This follows from l'ᵀHp=lᵀp. Collinearity is preserved, distances and angles generally are not.

Translation by (2,3) uses rows (1,0,2),(0,1,3),(0,0,1); (1,1) maps to (3,4). Affine transforms preserve parallelism; general homographies need not.

## 3. Camera model / 相机模型
World point X maps to camera coordinates Xc=RX+t, RᵀR=I, det R=1. Similar triangles give normalized coordinates x=Xc/Zc,y=Yc/Zc for Zc>0. Intrinsics K have rows (fx,s,cx),(0,fy,cy),(0,0,1), focal lengths in pixels, principal point in pixels, optional skew s. Hence p~K[R|t](X,Y,Z,1)ᵀ. Example fx=fy=1000,cx=500,cy=400, zero skew, camera point (0.1,0.2,1) m projects to (600,600) px. Doubling all coordinates leaves projection unchanged: single view cannot determine depth without constraints.

For a plane Z=0, H=K[r1 r2 t]. This derives the planar homography from the camera, not an arbitrary affine approximation. H has eight degrees of freedom up to nonzero scale. A plane through camera center degenerates. Lens distortion and nonplanar paper invalidate a single ideal homography.

## 4. Direct linear transform (DLT) / 直接线性变换
For correspondence (x,y)→(u,v), cross multiply:
u(h31 x+h32 y+h33)=h11 x+h12 y+h13;
v(h31 x+h32 y+h33)=h21 x+h22 y+h23.
With row-major h, stack rows
[x,y,1,0,0,0,-ux,-uy,-u]
[0,0,0,x,y,1,-vx,-vy,-v].
Then Ah=0. Four correspondences in general position (no three collinear in either set) determine H up to scale in the exact case. For noisy overdetermined data minimize algebraic residual with ||h||=1 using SVD. Algebraic error is not pixel reprojection error.

Normalize each point set: centroid c, mean Euclidean distance d from c, scale sqrt(2)/d. T maps p to scaled centered coordinates. Reject d≈0. Fit Hn to normalized points then H=Tdst^{-1} Hn Tsrc. Normalize by a safe nonzero scale (not always h33). Check rank, conditioning, determinant, denominator over region, convex orientation and residuals. Four-point minimal DLT needs full V (9×9), since A is 8×9.

Hand example: (0,0)→(0,0), (1,0)→(2,0), (0,1)→(0,1), (1,1)→(1,1). Set h33=1. First gives h13=h23=0; second h21=0,h11=2(h31+1); third h12=0,h22=h32+1; fourth h11=h22=h31+h32+1. Thus h31=0,h32=1,h11=h22=2. H rows (2,0,0),(0,2,0),(0,1,1). Interior (0.5,0.5) maps to (2/3,2/3); inverse y=v/(2-v), x=u/(2-v). If fourth destination instead (1,0.5), three destination points are collinear, so reject the degenerate correspondence set.

## 5. Robust estimation / RANSAC
Outliers from false finder detections break least squares. Sample four distinct correspondences, reject degeneracy, fit H, count inliers with forward reprojection error ||π(Hp)-q||≤τ pixels. If both coordinate sets noisy, use symmetric transfer error with consistent units or covariance weighting. With independent trials and inlier fraction w, all-inlier sample probability approximates w^4 (exact without replacement: choose(I,4)/choose(N,4)). Probability of no good sample after K trials is (1-w^4)^K. For confidence c, K≥ceil(log(1-c)/log(1-w^4)). Example w=0.5,c=0.99 gives 72 trials; degeneracy reduces effective probability. Handle w=0,1 separately and cap iterations.

    ROBUST_H(matches, threshold, seed, max_trials):
        best = none
        repeat up to max_trials:
            sample four distinct matches
            reject degenerate samples
            H = normalized_DLT(sample)
            score = inlier count and residual tie-break
            retain best valid model
        require at least four well-distributed inliers
        refit normalized_DLT on inliers
        refine geometric residual with robust nonlinear least squares
        recheck validity and inliers; return H or failure

Refinement can use Gauss–Newton/Levenberg–Marquardt: linearize residual r(h+δ)≈r+Jδ; solve (JᵀJ+λI)δ=−Jᵀr with gauge fixed, accept improving steps. RANSAC confidence is conditional on assumptions, not guaranteed correct payload.

## 6. Lens distortion / 镜头畸变
In normalized coordinates r²=x²+y², radial factor L=1+k1r²+k2r⁴+k3r⁶. Brown-style model:
xd=xL+2p1xy+p2(r²+2x²);
yd=yL+p1(r²+2y²)+2p2xy.
Example x=0.5,y=0,k1=-0.2, others zero: L=0.95, xd=0.475; fx=1000 means −25 px relative to ideal. Estimate intrinsics/distortion from multiple views of known planar target, validate held-out residuals and coverage. Invert distortion numerically with convergence and domain checks; fisheye needs suitable model. Distortion correction and homography are distinct operations.

## 7. Resampling and uncertainty / 重采样
Define H from canonical plane to undistorted image. For each output cell center, map forward by H, then distortion and intrinsics as appropriate to sample original image once; avoid repeated interpolation. Bilinear interpolation weights four neighbors by fractional coordinates (a,b): (1-a)(1-b),a(1-b),(1-a)b,ab. Example values 0,100,200,100 with a=b=0.5 give 100. For minification integrate/antialias; for classification use multiple samples inside cell and mark uncertain cells as erasures. Reject out-of-image points, near-zero denominators and insufficient local sampling.

Jacobian of u=(h11x+h12y+h13)/w gives du/dx=(h11-u h31)/w, similarly other entries. Singular values of local 2×2 Jacobian measure directional pixel scale; smallest singular value times cell pitch approximates worst directional pixels/cell. First-order covariance propagation JΣJᵀ quantifies local uncertainty; not valid near singularities.

## 8. VisualData experiments / 项目研究
Compare affine, normalized DLT, RANSAC+DLT, distortion-aware and local mesh correction on synthetic known transforms and independent physical captures. Vary tilt, distance, marker occlusion, lens, curved paper. Record marker localization error, held-out reprojection RMSE, worst local pixels/cell, symbol confusion, exact payload recovery, latency. Use asymmetric markers and protected metadata; reject ambiguous orientation. Geometry cannot restore frequencies lost in T008. Complexity: DLT with fixed nine columns O(N) for tall-matrix factorization; RANSAC scoring O(KN); resampling O(output samples). No measured results.

## References / 核查
- [OpenCV camera calibration documentation](https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html), opened 2026-12-12, pinhole and distortion equations inspected; implementation is optional.
- [Hartley and Zisserman, Multiple View Geometry, 2nd ed.](https://www.robots.ox.ac.uk/~vgg/hzbook/), official book page opened; full DLT chapter not inspected.
- Fischler and Bolles (1981), Random Sample Consensus, https://doi.org/10.1145/358669.358692 — DOI access failed; bibliographic pointer only.
Derivations and examples independently authored.
