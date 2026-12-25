# P03.1.6 Desktop interface language

- Task: [Issue #30](https://github.com/114qq/VisualData/issues/30).
- Base: `d143a20bdc9e5c0da3ddea069557557e2b7b8a5f` from [PR #43](https://github.com/114qq/VisualData/pull/43). Branch: `codex/p030-interface-language`.
- Implementation: English, Simplified Chinese and Japanese are selectable in the Professional and Simple layouts. The application restores the selection at launch. The new language only affects interface text. Imported bytes, edited text, verified output and the default card format are preserved.
- Environment: Windows x64 10.0.19045, Godot 4.6.3 stable, Python 3.10.11 for source tests and the packaged codec inherited from PR #43 for the desktop run.
- Commands: Godot `--headless --path godot/VDCodePrompt --script res://tests/<name>.gd`, once per test log. All seven scripts exited 0. The pre-existing focus test emitted its anchor warning. The localization regression asserts the decoded bytes and exact imported BOM/CRLF survive switching.
- Export: Godot `--headless --path godot/VDCodePrompt --export-release "Windows x64 Release" <output>/VDCodePrompt.exe`. First export startup reported a missing preloaded language script. Explicitly including the helper and catalog in the export preset fixed startup. The final Windows console executable ran with `--headless --quit-after 4` and no parse errors.
- GUI results: switched English → Simplified Chinese → Japanese, switched to Simple, generated and saved a card using the Japanese UI, restarted and observed Japanese restored, opened the Japanese text picker, then switched back to English. The bundled codec command `decode --image vdcode.png --output localization-decoded.bin` recovered the exact 27 synthetic UTF-8 bytes.
- Limits: Windows GUI verified. Some engine-provided secondary menus and tooltips may still use English. Translations await independent language review.
- Status: observed software execution on synthetic content. No independent reproduction yet.

## Adding a locale

In `godot/VDCodePrompt/i18n/interface.json`, add the locale code and its native display name under `languages`, then add the same code under each translated entry in `messages`. The language menu reads this list at startup. Strings without a translation display the English source. Keep placeholders such as `%d` and `%s` in source order. Test both layouts and the Windows export before submitting the updated catalog.
