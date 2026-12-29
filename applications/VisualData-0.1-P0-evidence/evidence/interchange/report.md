# Desktop package interchange · #60

[Workflow](https://github.com/114qq/VisualData/actions/runs/52322463901) · `8ebf2f9bea1e0c403b5a28e7b07dddc55762c37d` · **passed**

- Windows · `bundle-Windows` · `VisualData-0.1-windows-x64.zip` · SHA-256 `2778091c6432dea2780babc9e783ffb152db8a3b8a455f52ccdda7f1a9248865`
- Linux · `bundle-Linux` · `VisualData-0.1-linux-x86_64.tar.gz` · SHA-256 `0813a01ac484cf2fb3507d26b1b206c211453d44cac4e24a1bf5bf3bd4239ff7`

| From → to | Fixture | Input | Saved | Bytes and SHA-256 |
|---|---|---:|---:|---|
| Windows → Linux | empty | 0 | 0 | passed |
| Windows → Linux | binary | 7 | 7 | passed |
| Windows → Linux | bom-mixed | 34 | 34 | passed |
| Windows → Linux | maximum | 3313 | 3313 | passed |
| Windows → Linux | oversize | 3314 | — | rejected |
| Linux → Windows | empty | 0 | 0 | passed |
| Linux → Windows | binary | 7 | 7 | passed |
| Linux → Windows | bom-mixed | 34 | 34 | passed |
| Linux → Windows | maximum | 3313 | 3313 | passed |
| Linux → Windows | oversize | 3314 | — | rejected |

The 3314-byte case must be rejected without a card or saveable result. The comparison uses original and saved payloads. PNG compression may differ.

Raw evidence is in `exchange-produce-Windows`, `exchange-produce-Linux`, `exchange-consume-Windows` and `exchange-consume-Linux`. The `exchange-report` artifact contains this report and `manifest.json`.

Linux ran offline in a container. Windows used a System32-only PATH. Both used release executables, a test startup scene, mounted original product packs and their bundled codecs. Software test only.
