# Desktop package interchange · #60

[Workflow](https://github.com/114qq/VisualData/actions/runs/52120754959) · `1c8cfb99597d70887b2e3948f950246da4c0df0d` · **failed**

- Windows · `bundle-Windows` · `missing` · SHA-256 `unavailable`
- Linux · `bundle-Linux` · `VisualData-0.1-linux-x86_64.tar.gz` · SHA-256 `be051c515a5d60cf6f6f3c410c6958d2198d9c32811ca96600403171806c4955`

| From → to | Fixture | Input | Saved | Bytes and SHA-256 |
|---|---|---:|---:|---|
| Windows → Linux | empty | None | — | failed |
| Windows → Linux | binary | None | — | failed |
| Windows → Linux | bom-mixed | None | — | failed |
| Windows → Linux | maximum | None | — | failed |
| Windows → Linux | oversize | None | — | failed |
| Linux → Windows | empty | 0 | — | failed |
| Linux → Windows | binary | 7 | — | failed |
| Linux → Windows | bom-mixed | 34 | — | failed |
| Linux → Windows | maximum | 3313 | — | failed |
| Linux → Windows | oversize | 3314 | — | failed |

The 3314-byte case must be rejected without a card or saveable result. The comparison uses original and saved payloads. PNG compression may differ.

Raw evidence is in `exchange-produce-Windows`, `exchange-produce-Linux`, `exchange-consume-Windows` and `exchange-consume-Linux`. The `exchange-report` artifact contains this report and `manifest.json`.

Linux ran offline in a container. Windows used a System32-only PATH. Both used release executables, a test startup scene, mounted original product packs and their bundled codecs. Software test only.

## Failed checks

- Windows archive: [Errno 2] No such file or directory: 'evidence/bundle-Windows/VisualData-0.1-windows-x64.zip'
- Windows produce: [Errno 2] No such file or directory: 'evidence/exchange-produce-Windows/records.json'
- Windows consume: [Errno 2] No such file or directory: 'evidence/exchange-consume-Windows/records.json'
- Linux consume: [Errno 2] No such file or directory: 'evidence/exchange-consume-Linux/records.json'
- Windows to Linux empty: missing or invalid evidence: [Errno 2] No such file or directory: 'evidence/exchange-produce-Windows/empty.bin'
- Windows to Linux binary: missing or invalid evidence: [Errno 2] No such file or directory: 'evidence/exchange-produce-Windows/binary.bin'
- Windows to Linux bom-mixed: missing or invalid evidence: [Errno 2] No such file or directory: 'evidence/exchange-produce-Windows/bom-mixed.bin'
- Windows to Linux maximum: missing or invalid evidence: [Errno 2] No such file or directory: 'evidence/exchange-produce-Windows/maximum.bin'
- Windows to Linux oversize: missing or invalid evidence: [Errno 2] No such file or directory: 'evidence/exchange-produce-Windows/oversize.bin'
- Linux to Windows empty: missing or invalid evidence: ('Windows', 'consume')
- Linux to Windows binary: missing or invalid evidence: ('Windows', 'consume')
- Linux to Windows bom-mixed: missing or invalid evidence: ('Windows', 'consume')
- Linux to Windows maximum: missing or invalid evidence: ('Windows', 'consume')
- Linux to Windows oversize: missing or invalid evidence: ('Windows', 'consume')
