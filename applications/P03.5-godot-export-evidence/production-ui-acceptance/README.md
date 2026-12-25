# P03.5 production UI supplementary acceptance (#26)

2026-12-22. This is an additional test of the unchanged previously measured Windows production export from code commit `a7fc5d688f3d073339106ee5fea2a74e449ee310`, PR #28. No source rebuilt or changed. The owner of issue #26 was rechecked as `114qq`. The test used the existing non-elevated Windows host and the installed production EXE, with desktop computer-use interaction (not Godot editor or QA startup scene). All test content is synthetic.

## Results

| Test | Result |
|---|---|
| Production GUI opens | PASS — actual exported VDCodePrompt.exe shows Create/Decode tabs |
| Type synthetic prompt, Generate VDCode PNG, select Save | PASS — UI reported created 30 bytes and digest |
| Select Decode, open generated file | PASS — production preview showed exact prompt and matching digest |
| Save exact recovered bytes | PASS — UI reported 30 bytes saved; binary compared byte-for-byte with source |
| Import valid UTF-8 text with BOM and two CRLF newlines | **FAIL** — production UI incorrectly said "Selected file is not valid UTF-8" and retained prior editor contents |
| Network disconnected / clipboard semantics / clean VM | NOT RUN |

Synthetic prompt `VisualData acceptance test 123` corresponds to 30 UTF-8 bytes, SHA-256 `c54d3a2699a33902d71c717d62517c4d7765e2fbb62623aaf0671dafbe464be7`. The actual GUI-generated PNG and actual recovered binary are preserved in this folder. The UI's Generate and Decode displays returned the same expected digest. The BOM fixture is also preserved. Python strict UTF-8 decoding succeeded on all 26 bytes of that fixture, which starts with EF BB BF and contains exactly two CRLF sequences. No existing user file was overwritten. After moving the three test outputs to evidence, all original 1277 production distribution entries and SHA-256 hashes were reverified against the original manifest. The test app was closed.

## Failure diagnosis (read-only)

The current production `godot/VDCodePrompt/scripts/main.gd` uses `raw.get_string_from_utf8()` then rejects input when `decoded.to_utf8_buffer() != raw`. A transient Godot 4.6.3 headless probe (no project source change) independently showed the UTF-8 conversion removes the BOM, even with valid UTF-8. CRLF without BOM round-trips through the conversion. Thus the equality test conflates normalization/BOM removal with invalid UTF-8. This is separate from codec file-byte round trips, which passed in the earlier QA release. The editor's subsequent newline/byte-buffer behavior still needs verification.

Reproduce probe using a temporary SceneTree script and `Godot_v4.6.3-stable_win64_console.exe --headless --path godot/VDCodePrompt --script <probe.gd>` (exit 0):

```gdscript
extends SceneTree
func _initialize() -> void:
    var cases = {"plain": "hello".to_utf8_buffer(), "crlf": "one\r\ntwo\r\n".to_utf8_buffer(), "bom": PackedByteArray([239,187,191]) + "hello".to_utf8_buffer(), "bom_crlf": PackedByteArray([239,187,191]) + "one\r\ntwo\r\n".to_utf8_buffer()}
    for label in cases:
        var raw: PackedByteArray = cases[label]
        var recovered = raw.get_string_from_utf8().to_utf8_buffer()
        print(label, " raw_hex=",raw.hex_encode()," roundtrip_hex=",recovered.hex_encode()," exact=",raw == recovered)
    quit()
```

This is a defect report for ChatGPT and the owner to authorize as a distinct fix. Recommended follow-up is strict UTF-8 validation with original byte preservation for unedited imports, explicit behavior on edits, and regression coverage for valid BOM, CRLF, malformed UTF-8 and actual exported UI. Do not silently strip BOM or change M001. No fix is made in this supplement; do not claim this UI gate passed.
