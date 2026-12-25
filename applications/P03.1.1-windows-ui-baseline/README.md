# P03.1.1 — Windows production UI baseline, Issue #31

## Environment and provenance

- Observed on 2026-12-25 (Windows local date), Windows 10 Pro x64 build 19045, 1920×1080 display. Windows Display Settings confirmed 100%, 125%, and 150%. The application was restarted after each scale change. The original 125% setting was restored and verified.
- Source checkout `716217004c7b9e71828326573db88598eb3b58c7` ([reviewed PR #32](https://github.com/114qq/VisualData/pull/32)) in an isolated Git worktree. Inspected `project.godot`, `scripts/main.gd`, and the Windows export script. The historical GitHub CI run and earlier PR roundtrip are separate from this local run.
- Fresh normal production Windows x64 export with official Godot `4.6.3.stable.official.7d41c59c4` and matching Windows templates. Ran `packaging/export-godot-windows.ps1 -GodotExe <official Godot> -CodecDirectory <existing standalone codec> -OutputDirectory <new dist-baseline directory>` (exit 0, [build log](build.txt)). Used the existing standalone codec binary as an export input. Launched `VDCodePrompt.exe` directly from the new output. No acceptance preset, editor scene, or headless UI checks were used for these results.
- Export SHA-256: `VDCodePrompt.exe` `91724f15024a3a545e28ccd83134403d31ce2323a38e51c95e4dfa282f732ab6`, `VDCodePrompt.pck` `876488e211235496053476d5e664781820e4c9591bf4c1b74c55833449f27cc3`, bundled `vdcode-codec.exe` `8edfe84680a0182eaa4aa89a3d8b6c1ef377547c0476b033d11f6e0f210376cb`.

## Reproduction and observed results

| Check | Result | Steps and observations | Evidence |
| --- | --- | --- | --- |
| Create empty | PASS | Launch the export at default size. Create opens with a placeholder and a zero-byte status. | [01](screenshots/01-create-empty.jpg) |
| Create populated | PASS | Enter `VisualData baseline sample 031` without a newline. Status shows 30 UTF-8 bytes. | [06](screenshots/06-create-populated.jpg) |
| Generate card | PASS | Choose Generate VDCode PNG and save as `ui-baseline-card.png` in the isolated output directory. Status confirms a verified card. The result is communicated through status and a dialog. | [07](screenshots/07-generated-card.jpg) |
| Decode empty | PASS | Switch to Decode before opening any image. The preview has a placeholder and exact save is disabled. | [08](screenshots/08-decode-empty.jpg) |
| Decode valid card | PASS | Open the generated PNG. The expected text is visible, exact save becomes enabled, and the app reports 30 bytes and the digest below. | [09](screenshots/09-decode-success.jpg) |
| Decode invalid file after success | PASS | Open a synthetic 26-byte non-image named `ui-baseline-invalid.png`. The failure clears the prior preview and disables exact save. The dialog displays the codec's raw JSON failure. | [10](screenshots/10-invalid-image.jpg) |
| Over-limit guard | PASS | Paste 3314 ASCII bytes. The byte counter reports the 3313-byte limit. Generate remains enabled and opens a blocking message without a file picker. The typed content stays in the editor. | [11](screenshots/11-over-limit.jpg) |
| Existing-file prompt and cancellation | PASS | At 125%, launch with `--resolution 960x640`, decode the valid card, select exact save and target the synthetic invalid PNG. The Godot file dialog shows an overwrite prompt. Cancel it, then cancel the picker. The synthetic target retains its SHA-256. | Manual observation and target hash below. The dialog capture is omitted because it includes the local path. |
| Long path in the overwrite prompt | FAIL | In that same 125%/960×640 case, the first line containing the path runs off the right edge. The overwrite question and both controls remain visible. | Manual observation. |
| Application-level `Save refused` callback | NOT RUN | Stopped at the file dialog's overwrite prompt. The app-level callback is a separate guard. | — |
| Keyboard focus | PASS | From fresh Create, press Tab repeatedly. Visible focus visits Create tab, Import, Generate, then the editor. Scope is forward traversal of these controls. | [02](screenshots/02-keyboard-tab-first.jpg), [03](screenshots/03-keyboard-import-focus.jpg), [04](screenshots/04-keyboard-generate-focus.jpg), [05](screenshots/05-keyboard-editor-focus.jpg) |
| Keyboard-only completion, reverse traversal and assistive technology | NOT RUN | Forward focus check only. | — |
| Default-size drag to smaller window | NOT RUN | An attempted bottom-right drag did not change the captured bounds. The absolute minimum usable size is undetermined. | [12](screenshots/12-resize-attempt.jpg) |
| 100% / 960×640 requested | PASS | Relaunch with `--resolution 960x640`. Empty Create and Decode show complete navigation, controls, fields, and bottom status. | [13](screenshots/13-scale-100-create-960x640.jpg), [14](screenshots/14-scale-100-decode-960x640.jpg) |
| 125% / 960×640 requested | PASS | Relaunch at the restored scale with the same argument. Both empty tabs and status fit. See the separate long-path finding for the dialog. | [17](screenshots/17-scale-125-create-960x640.jpg), [18](screenshots/18-scale-125-decode-960x640.jpg) |
| 150% / 960×640 requested | PASS | Relaunch with the same argument. Both empty tabs and status fit. | [15](screenshots/15-scale-150-create-960x640.jpg), [16](screenshots/16-scale-150-decode-960x640.jpg) |

The project default is 1000×720. The ordered capture dimensions including window chrome at 100%, 125%, and 150% for the 960×640 requests are 962×672, 770×543, and 641×457. The capture system reports scaled bounds, so these dimensions are not separate app viewport settings. The DPI comparison covers empty-state layout on both tabs. The workflow evidence covers the original 125% setting.

The app reported the same 30-byte source and recovered digest, `4d6fc666218d100e2d5b2b14b92caadabd3a5db573fab9b1e9c3718ea2892f9c`. The PNG file SHA-256 is `bfc0c006dfcd14028aa4120c6cac4aad5e4b9190d55d0a6971d41ca8575a2bb6`. The invalid synthetic target's on-disk SHA-256 before and after cancellation is `80dfc7ade79a2161ce4309877e8fc08a7faaa763125aa4255cf74e60a7cc22e9`. A separate exact recovered file was not written in this run.

## UX observations and handoff

The tabs and fields align consistently. Primary and secondary actions in each toolbar have nearly the same visual weight, while the detailed success digest competes for space in the small bottom status line. Read-only preview text is visually subdued, and a long uninterrupted line in the Create editor extends horizontally. No automated contrast or assistive technology claims are made.

For ChatGPT's Issue #30 design work, use the raw JSON error and clipped overwrite path as concrete cases to address in the visual spec. Retain distinct empty, verified, and failed Decode states, and preserve the visible focus treatment. The smallest useful independent follow-up is to verify the app-level existing-file refusal with a disposable fixture, then exercise keyboard-only completion on the revised UI.

Evidence status is locally observed production software behavior. This commit contains the report, sanitized export log, untouched window captures, and [SHA-256 manifest](SHA256SUMS). ChatGPT's independent review of this baseline is pending.
