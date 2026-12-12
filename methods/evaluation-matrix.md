# Candidate evaluation matrix / 综合候选方法评价矩阵

All ten methods are drafted hypotheses, not measured rankings. L0 G192, total100×100mm, D30976, pitch.5mm; net bytes before compression, includes declared ECC/hash, not equal reliability. M009/M010 are compositional, not independent alphabets.

| ID | Alphabet / design | Net B | Key channel risk | Calibration / decoder | Primary comparator |
|---|---|---:|---|---|---|
| M001 | binary 2 | 3313 | blur, contrast | threshold | QR/tiled QR |
| M002 | gray 4/8 | 6658/10003 | tone mapping | gray pilots | M001 |
| M003 | color 4/8 | 6658/10003 | gamut, light | color prototypes | M002,JAB |
| M004 | shape4 | 6658 | small holes/gaps | templates/moments | M001 |
| M005 | orientation4/8 | 6658/10003 | rotation, blur | axial angle | M004 |
| M006 | texture4/8 | 6658/10003 | aliasing, MTF | DFT/Gabor | M005 |
| M007 | H16 | 13348 | color/shape coupling | joint classifier | M003/M004 |
| M008 | L2 | 13316 | fine detail loss | mean/Haar | M001,H16 |
| M009 | binary profile3/4 | 3313/3281 | burst, map mismatch | confidence+RS | M001 |
| M010 | C0 spatial composite | 7915 | region loss, calibration | binary+H16 | H16,L2 |

M008 prefix3313; M009 profile4 prefix923; M010 C0 prefix1257. Other methods no partial payload contract. Monochrome suitability is a hypothesis for M001/2/4/5/6/8/9 binary; M003/7/10 full color data may be lost in grayscale. No numerical scores without evidence.

## Evaluation protocol
For each method record area including quiet zones, payload length, compressed bytes separately, pitch, overhead breakdown, channel/device, exact full success, prefix success where applicable, confidence intervals, failure stage, symbol/byte errors and erasures, mutual information estimate, latency/memory, ink and calibration cost. Compare equal area AND payload; separately search maximum feasible payload at target reliability. Include QR/tiled QR with independent decoder and JAB if available. Do not compare nominal capacities as performance. Mark unsupported/failed tests explicitly, no imputation.
Evidence levels: D0 theory; D1 independent digital vectors; D2 held-out synthetic channel; D3 physical pilot; D4 confirmatory independent captures. All M-series currently D0. Promote only after recorded gate, not by document completion. Pareto frontier only on comparable measured strata. Archive negative results.
