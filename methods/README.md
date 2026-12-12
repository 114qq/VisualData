# Candidate methods / 技术方法

| Representation | Potential advantage | Main failure mode |
|---|---|---|
| Binary contrast | Monochrome print, simple threshold | Blur, low contrast |
| Grayscale | More states per cell | Exposure and tone mapping |
| Color | More states per cell | Printer gamut, lighting, white balance |
| Shape | Geometric distinction | Small-scale blur |
| Orientation | Multiple states | Rotation ambiguity |
| Texture | Frequency/orientation cues | Resampling, JPEG |
| Hybrid | Combined cues | Calibration and complexity |

Baseline: standard tiled QR, with quiet zones and block identifiers. Compare candidates at equal total area, payload, device and channel conditions. Include locator and calibration overhead; report exact recovery and failures. Do not assume more states yield more usable capacity. Start with binary, then evaluate alternatives.

## M-series / 候选方法体系

| ID | Method | Status |
|---|---|---|
| M001 | [Binary spatial matrix / 二进制空间矩阵](M001-binary-spatial-matrix.md) | Candidate drafted |
| M002 | [Multilevel grayscale / 多级灰度](M002-multilevel-grayscale.md) | Candidate drafted |
| M003 | [Multistate color / 多状态颜色](M003-multistate-color.md) | Candidate drafted |
| M004 | [Geometric shape / 几何形状](M004-geometric-shape.md) | Candidate drafted |
| M005 | [Orientation / 方向旋转](M005-orientation-rotation.md) | Candidate drafted |
| M006 | [Spatial texture / 空间纹理](M006-spatial-texture.md) | Candidate drafted |
| M007 | [Color-geometry hybrid / 颜色几何混合](M007-color-geometry-hybrid.md) | Candidate drafted |
| M008 | [Multiscale / 多尺度](M008-multiscale-visual.md) | Candidate drafted |
| M009 | [Adaptive spatial ECC / 自适应纠错](M009-adaptive-spatial-ecc.md) | Candidate drafted |
| M010 | [Layered composite / 多层复合](M010-multilayer-composite.md) | Candidate drafted |

M009 and M010 can compose with other methods. IDs stable; no novelty or performance claim. [Shared pilot](../research/M001-M002-pilot-plan.md).

[Color and shape pilot](../research/M003-M004-pilot-plan.md). H0 method IDs 3/4 are proposed extensions; legacy readers reject unknown IDs.

[Orientation and texture pilot](../research/M005-M006-pilot-plan.md). H0 method IDs 5/6 are experimental extensions.

[Hybrid and multiscale pilot](../research/M007-M008-pilot-plan.md). H0 method IDs 7/8 and layered ECC profile2 are experimental extensions; unknown IDs must be rejected.

[Evaluation matrix](evaluation-matrix.md) and [M009/M010 pilot](../research/M009-M010-pilot-plan.md). All ten candidate drafts complete, evidence level D0 only. M009 profiles3/4 overlay method1; M010 method10/profile5 is experimental. Unknown combinations rejected.
