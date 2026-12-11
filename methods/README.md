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
