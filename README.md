# VisualData

An open visual data encoding protocol for high-capacity, printable, robust and offline digital information exchange.

[中文文档](README.zh-CN.md)

## Vision
Encode complete digital payloads into images that can survive printing, photography, screenshots and copying without a central server. AI prompt sharing is the first application; arbitrary binary data is a longer-term goal.

## Status
Experimental research, not a stable standard. Capacity and physical recovery targets are unverified. General multimodal AI cannot be assumed to decode arbitrary visual codes; a compatible decoder is required.

## Approach
Start with UTF-8, lossless compression, integrity checks and tiled standard QR codes. Measure exact recovery before developing custom monochrome or color symbols. Optional encryption will use established authenticated cryptography.

See [roadmap](ROADMAP.md), [protocol overview](specification/overview.md), [research](research/README.md) and [contributing](CONTRIBUTING.md).

License: Apache-2.0.
