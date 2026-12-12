# Mathematical models / 数学模型

## Capacity
For rectangular usable dimensions W,H and square pitch s in the same units, N = floor(W/s) floor(H/s). With M distinguishable equiprobable states, raw ideal capacity is N log₂(M) bits. For non-power-of-two M, achieving this bound requires block mapping; fixed binary mapping may waste states. Let η be the net fraction after framing, calibration, ECC and other overhead. Ideal net payload C = N log₂(M) η / 8 bytes. Include quiet zones in reported total area. Original text capacity depends on measured compression ratio; do not equate it with net payload.

Example: W=H=100 mm, s=0.5 mm, M=4, η=0.65 gives 6500 bytes before any text expansion from decompression. This is a hypothetical bound, not a measured result.

## Channel
A simplified planar model is y = Q(B(W_H(x)) + n), where W_H is projective warp, B blur, n noise and Q sampling/quantization. Real print/photo channels may also include nonlinear color transforms, clipping, local deformation and compression. Model parameters must be measured; errors may be correlated.

## Optimization
Maximize net payload bytes / total cm² subject to exact recovery probability ≥ p₀ under a declared channel distribution, plus cost and latency limits. Estimate recovery from repeated trials with confidence intervals; compare methods on matched conditions. Shannon capacity requires a specified channel model; the grid formula is not Shannon capacity.

## Integrated model

See [end-to-end visual channel](end-to-end-visual-channel.md) for the combined T001–T010 model.
