# T010 — Capacity and reliability optimization / 视觉编码容量与可靠性优化

Status: theoretical tutorial, not experimental results. Integrates T001–T009.

## 1. Decision variables / 决策变量
Let θ=(pitch s, alphabet M, layout, reserved cells, ECC block parameters n,k, interleaving, classifier threshold, compression mode). Some are discrete, others continuous. Let total area A include borders; usable grid N=floor(W/s)floor(H/s), Nd=N−Nreserved. For M=2^b and complete RS byte blocks, J=floor(Nd b/(8n)); net payload B=max(0,Jk−H) bytes for header H inside protected data. Other overhead (outer parity, encryption tags, dictionary, padding) must be explicitly counted once. Non-power-of-two mapping requires radix blocks. Density D=B/A in bytes/cm². Original bytes depend on actual compression, not a fixed universal ratio.

Example total 100 cm², usable 96×96 mm, pitch 0.5 mm, Nd=34816, M=4, RS(255,223), H=64: J=floor(69632/2040)=34, B=34×223−64=7518 bytes, D=75.18. This assumes no other costs; no reliability claim.

## 2. Objective and constraints / 约束优化
Maximize D(θ) subject to Pθ(exact recovery)≥p0, latency≤Lmax, memory≤Mmax, and feasible geometry. Define probability over declared payload/device/channel distribution; alternatively require each prespecified stratum to meet threshold. Use confidence lower bounds for acceptance, not just point estimates. Robust design may maximize worst-stratum density or minimize worst-stratum failure. Averages can hide poor lighting or device-specific failures.

For smooth continuous relaxation minimize f subject to g_i≤0,h_j=0. Lagrangian L=f+Σλ_i g_i+Σν_j h_j. KKT conditions: stationarity ∇L=0, primal feasibility, λ≥0, λ_i g_i=0. Necessary under suitable constraint qualification; sufficient for convex problem with convex inequalities and affine equalities. Discrete grid and ECC choices are not generally convex.

Hand example: maximize xy with x+y=10, x,y≥0. Interior ∇(xy)=(y,x)=λ(1,1) implies x=y=5, product25; endpoints zero. Equivalently xy=x(10−x)=25−(x−5)². This is illustrative allocation, not a physical capacity law.

## 3. Pareto frontier / 多目标优化
Maximize density and recovery, minimize latency. A dominates B if no worse in every objective and strictly better in at least one. Example hypothetical:
| design | B/cm² | recovery | ms |
|---|---:|---:|---:|
| A | 40 | .999 | 100 |
| B | 60 | .995 | 120 |
| C | 80 | .970 | 160 |
| D | 50 | .990 | 140 |
B dominates D; A,B,C nondominated. At target .99 and latency≤150, B has highest density. These probabilities are invented teaching inputs, not measurements. Weighted sums need normalized units and may miss nonconvex Pareto points; epsilon-constraint search is appropriate for discrete candidates.

## 4. Error model / 概率模型
For independent symbol outcomes correct/error/erasure with probabilities pc,pe,pv summing to one, RS block guaranteed-region probability is
$$P_G=\sum_{2e+v\le n-k}\frac{n!}{e!v!(n-e-v)!}p_e^e p_v^v p_c^{n-e-v}.$$
Derive by counting assignments of e errors and v erasures. This is probability of being within guaranteed correction radius, not exact decoder success outside it. With no erasures it reduces to binomial CDF up to floor((n-k)/2). Example n=5,k=3,pe=.1: P_G=.9^5+5(.1)(.9)^4=.91854. Two independent blocks both within bound with probability .8437157316. Correlated damage invalidates product. A common latent condition Z gives E[P_G(Z)^J] for conditionally independent identical blocks, generally not (E[P_G])^J. Include localization and header failure, e.g. P(success)=P(locator)P(header|locator)P(payload exact|locator,header). Do not assume independent stages.

For cell error p and b bits/cell with m=8/b independent cells/byte (b divides 8), byte error=1−(1−p)^m when any cell error changes its bits. For p=.01,b=2, result .03940399. Confidence-based erasure threshold trades pe against pv; estimate joint confusion and erasure probabilities on held-out data.

## 5. Statistical evidence / 统计推断
For independent Bernoulli exact recovery trials, estimator p̂=S/N has variance p(1−p)/N. Wilson interval follows by solving (p̂−p)²≤z²p(1−p)/N:
$$\frac{\hat p+z^2/(2N)\pm z\sqrt{\hat p(1-\hat p)/N+z^2/(4N^2)}}{1+z^2/N}.$$
For one-sided exact lower confidence bound with all N successes, solve p_L^N=α, hence p_L=α^(1/N). To demonstrate p≥.99 at one-sided 95% confidence with zero failures requires N≥ceil(log(.05)/log(.99))=299 independent trials. For .999 requires 2995. With failures use exact binomial inversion or prespecified Wilson method. Multiple strata/designs require multiplicity control or independent final validation. Repeated crops of same photo are not independent; use print/capture clusters and cluster-aware uncertainty.

## 6. Monte Carlo / 蒙特卡洛
Sample payload and channel parameters from declared distributions, render, degrade, decode and compare exact bytes. By law of large numbers sample mean converges to model probability; standard error approximately sqrt(p̂(1−p̂)/N) away from boundaries. Example p=.99,N=10000 gives SE≈.000995; zero observed failures does not imply zero risk. Rare failures may need stratified or importance sampling with correct likelihood weights and uncertainty. Use seeded random streams, common random numbers for paired candidate comparison, separate tuning and validation seeds. Simulation estimates model behavior, not physical truth.

    EVALUATE(theta, scenarios, seeds):
        for scenario,seed in fixed trial manifest:
            payload,channel = sample(scenario,seed)
            image = encode(payload,theta)
            observed = simulate_or_capture(image,channel)
            result = decode(observed,theta)
            record exact_bytes_equal, failure_stage, latency, errors, erasures
        return density, per_stratum_success, confidence_bounds, latency_quantiles

    SEARCH(candidates, training_manifest, validation_manifest):
        evaluate all candidates on training manifest
        discard infeasible designs; compute nondominated set
        select candidate by prespecified target and tie-break
        freeze parameters and evaluate on independent validation
        accept only if all required confidence bounds meet targets

Grid search O(KT C) for K designs,T trials,cost C per trial; pairwise Pareto filtering O(K²d) for d objectives. Random search, Bayesian optimization or evolutionary search can reduce evaluations but do not prove global optimum. Keep simple exhaustive baseline for small spaces.

## 7. Research design / 实验设计
Start with tiled QR and monochrome custom grids, then grayscale/color. Factor pitch, alphabet, parity, interleaving, capture angle, light and device; randomize order, block by printer/paper/device. Use pilot to estimate variance, then freeze primary metric and sample size. Compare matched area including quiet zones and matched payloads; report maximum supported payload at declared recovery target rather than cherry-picking. Record failure taxonomy: locator, header, sampling, ECC, integrity, decompression, wrong output. Report all failures, confidence, compute and cost. Separate simulated from physical results.

## 8. Integrated decision / 综合模型
See [end-to-end model](../models/end-to-end-visual-channel.md) and [experimental roadmap](../research/experimental-roadmap.md). Research questions: optimal pitch vs MTF; erasure threshold vs ECC; outer tile redundancy vs area; compression gain vs framing; generalization to unseen devices. No optimal parameters established.

## References / 核查
- [Boyd and Vandenberghe, Convex Optimization](https://web.stanford.edu/~boyd/cvxbook/), official book page opened 2026-12-12; full chapters not inspected.
- [NIST Engineering Statistics Handbook, confidence intervals](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm), opened 2026-12-12; Wilson and exact binomial methods inspected.
- Deb, Multi-Objective Optimization Using Evolutionary Algorithms, 2001 — bibliographic pointer, not inspected.
- T002, T004, T007–T009 for internal derivations. Examples are hypothetical, not benchmark data.
