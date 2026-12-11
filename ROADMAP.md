# Roadmap / 研发路线

- v0.1: Java 21/Maven reference prototype; UTF-8, GZIP, bounded container, integrity check, tiled QR baseline and exact round-trip tests.
- v0.2: Print/photo/screenshot benchmark; publish raw measurements and failure cases.
- v0.3–0.5: Custom monochrome symbols, geometric correction, block erasure recovery; compare against QR baseline.
- v0.6–0.7: Color calibration, capacity optimization, optional authenticated encryption and security tests.
- v0.8–0.9: Offline web/CLI SDKs, interoperability and optional AI tool integration.
- v1.0: Freeze a specification only after reproducible physical tests, independent implementations and compatibility review.

Initial research target: 10–20 KB original text on a 10 × 10 cm print; not a performance claim. Measure actual compressed bytes, area, exact recovery rate and latency. Dates and capacity are not commitments.
