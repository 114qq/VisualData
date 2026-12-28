# VisualData 0.1 — Owner Acceptance Kit

**Status:** Candidate handoff only. This document does not approve merge or release.

**Pinned source:** `fa44ce8316ee954cc0f99f0afa8074fa4bb3e13e`  
**Product PR:** [#73](https://github.com/114qq/VisualData/pull/73)  
**Package/interchange run:** [GitHub Actions #52238526536](https://github.com/114qq/VisualData/actions/runs/52238526536)

> The package hashes below identify the build from the pinned source above only. If this document is merged or any product source changes, rebuild both packages and replace the hashes and artifact links with the new run. Never reuse these hashes for a different source commit.

## 1. Download the pinned candidate

Open the Actions run above and download the matching artifact:

| Platform | Actions artifact | Archive filename | SHA-256 |
|---|---|---|---|
| Windows x64 | `bundle-Windows` | `VisualData-0.1-windows-x64.zip` | `53c004da6ec1f5c1cb47c68936840558d8126174536837557018e93851f63fcd` |
| Linux x86_64 | `bundle-Linux` | `VisualData-0.1-linux-x86_64.tar.gz` | `db35dca64ddc7799a87ce20339ceb2ad9d3af260c0cff90753ff8635ded5024b` |

Verify the downloaded archive before extracting it.

**Windows PowerShell**

```powershell
Get-FileHash .\VisualData-0.1-windows-x64.zip -Algorithm SHA256
```

**Linux**

```bash
sha256sum VisualData-0.1-linux-x86_64.tar.gz
```

The calculated hash must exactly match the table. If it does not, stop and report the mismatch.

## 2. Extract and launch

### Windows x64

1. Extract the complete ZIP into a new folder. Do not move individual files out of the archive.
2. Keep `VDCodePrompt.exe`, `VDCodePrompt.pck`, the entire `codec/` directory and `samples/` together.
3. Launch `VDCodePrompt.exe`.
4. No separately installed Python or Godot editor should be required.
5. Windows supports **Copy image**. Keep the preview open until the application confirms that copying succeeded.

### Linux x86_64

1. Extract the complete tar.gz archive into a new folder.
2. In the extracted folder, verify the included file manifest and launch:

```bash
sha256sum -c SHA256SUMS
./VisualData.x86_64
```

3. Keep `VisualData.pck`, the entire `codec/` directory and `samples/` together.
4. The package targets Ubuntu 24.04 x86_64 desktop. No separately installed Python or network access should be required for file conversion.
5. Linux does **not** provide product-side Copy image. Use **Save PNG**.

For both platforms, test once with the network disconnected after the package has been downloaded. This is an offline application test, not an assertion that the operating system has no other runtime requirements.

## 3. What is already automated — and what is not

### Existing evidence tied to source `fa44ce8`

- Product PR #73 has **10/10 successful check runs**, including M001 regression, Windows Godot UI smoke, Linux desktop package, Windows/Linux producer and consumer jobs, and the interchange audit.
- Interchange run #52238526536 used Windows and Ubuntu 24.04 hosted runners. Its audit contains ten rows: empty, binary, BOM/mixed-line-ending and maximum-capacity fixtures in both directions recovered byte-for-byte; both 3314-byte over-capacity cases were rejected.
- Clipboard QA PR #68 has successful Windows and Ubuntu 24.04 hosted jobs. The Windows job reads through a disposable PowerShell desktop clipboard; the Linux job uses an isolated X11/xclip display to read an externally supplied PNG. This does not mean Linux has a product-side Copy image feature.
- Offline self-check PR #82 has successful Windows and Ubuntu 24.04 jobs. It is a seven-byte smoke check, not a substitute for the full product workflow or manual GUI acceptance.
- Automated Create captures are present at:
  - `applications/VisualData-0.1-desktop-evidence/screens/create-640x480.png`
  - `applications/VisualData-0.1-desktop-evidence/screens/create-1000x720.png`
- Additional Read/preview/Copy captures are in `applications/VisualData-0.1.2-png-share/screens/`.

### Recorded test environments

- The #73 local software regression notes Windows x64, Godot 4.6.3 stable, CPython 3.10.11, Pillow 12.3.0, OpenCV 5.1.0 and NumPy 2.2.6. This is a development/test environment, not a clean user machine.
- Hosted Windows checks use `windows-latest`; Linux package and interchange checks use `ubuntu-24.04`.
- The Linux package workflow additionally launches the extracted package inside an Ubuntu 24.04 offline container with no network, read-only root filesystem and a non-root user.
- Earlier UI evidence records Windows 10 Pro build 19045, but that historical environment must not be assumed to describe a new owner test. Record the exact OS version/build used for every manual acceptance session.

### Still requiring owner-operated manual acceptance

- Clean Windows and Linux user machines, with network disconnected.
- Real GUI operation of the complete Create → save PNG → transfer original file → Read → save exact bytes workflow.
- Actual file transfer between two physical devices or two independent user accounts.
- DPI scaling at 100%, 125% and 150%, and window layout at both 640×480 and 1000×720.
- First-run operating-system warnings, path permissions, Unicode/space paths and real desktop behavior.
- A manual comparison of the original and recovered file hashes.

Hosted CI, headless tests and automated screenshots are not evidence of these manual checks.

## 4. Manual acceptance checklist

Run the checks on each platform separately. Use a new temporary working directory and preserve the original source files.

| # | Test | Expected result | Result / evidence |
|---:|---|---|---|
| 1 | Launch on a clean machine with network disconnected | Application starts; no system Python or Godot editor required | Pending |
| 2 | Use a 640×480 window | Controls and text remain visible and usable | Pending |
| 3 | Use a 1000×720 window | Controls and text remain visible and usable | Pending |
| 4 | Test 100%, 125% and 150% display scaling | No clipped controls, overlap or unreadable text | Pending |
| 5 | Create ordinary English and Chinese text | PNG is generated and local verification succeeds | Pending |
| 6 | Import an arbitrary binary file | Original bytes are preserved; binary is not routed through text editing | Pending |
| 7 | Create from an empty file (0 bytes) | Empty payload is accepted and recovers as 0 bytes | Pending |
| 8 | Import UTF-8 BOM with CRLF/LF line endings | Exact original byte sequence is recovered | Pending |
| 9 | Import a 3313-byte file | Maximum-capacity payload is accepted and recovered exactly | Pending |
| 10 | Import a 3314-byte file | Clear rejection; no stale previous result can be saved | Pending |
| 11 | Save PNG under a new filename and reopen it | Saved PNG is readable and verifies | Pending |
| 12 | Transfer the original PNG as a file attachment | Receiver obtains the original PNG file, not a screenshot or converted preview | Pending |
| 13 | Read the received PNG on the other device | Verification succeeds and recovered length is correct | Pending |
| 14 | Save recovered bytes to a new path | File content matches the original byte-for-byte | Pending |
| 15 | Compare SHA-256 of original and recovered files | Hashes match exactly | Pending |
| 16 | Use Chinese characters and spaces in source/destination paths | Import, save and compare work correctly | Pending |
| 17 | Choose an already existing destination | Application refuses overwrite; existing file remains unchanged | Pending |
| 18 | Open an invalid/corrupted image after a successful Read | Old result is invalidated and cannot be saved as the new result | Pending |
| 19 | Cancel Create / close preview / close while saving | UI feedback is accurate; no false success is shown | Pending |
| 20 | Repeat the transfer using platform-supported workflow | Windows Copy image only after success confirmation; Linux Save PNG | Pending |

For the cross-device test, send the **original PNG file as an attachment**. Do not test a chat thumbnail, screenshot, pasted preview, JPEG conversion, resize, crop or third-party image transformation as though it were supported.

### Hash comparison commands

**Windows PowerShell**

```powershell
Get-FileHash .\original.bin -Algorithm SHA256
Get-FileHash .\recovered.bin -Algorithm SHA256
```

**Linux**

```bash
sha256sum original.bin recovered.bin
```

The two SHA-256 values must be identical. Keep both files until the comparison is complete.

## 5. Manual test record

Create one record per machine/package combination.

| Field | Value |
|---|---|
| Tester | Pending |
| Date and local time | Pending |
| Device/model | Pending |
| OS edition, version and build | Pending |
| Architecture | Pending |
| Display resolution | Pending |
| Display scaling / DPI | Pending |
| Window size | Pending |
| Product source SHA | `fa44ce8316ee954cc0f99f0afa8074fa4bb3e13e` (replace after rebuild) |
| Package filename | Pending |
| Package SHA-256 | Pending |
| Overall result | Pending |
| Screenshot/log directory | Pending |

For each checklist row, record **PASS**, **FAIL** or **NOT RUN**, plus a screenshot/log path. Do not mark a row PASS based only on an existing CI log.

### Failure report format

```text
source SHA:
package filename and SHA-256:
OS edition/version/build:
device:
display resolution and DPI:
window size:
test number:
exact reproduction steps:
expected result:
actual result:
screenshot/log path:
reproducible (yes/no):
```

## 6. Product boundaries and safety notes

- M001 revision 0 only; one card stores 0–3313 bytes. The original filename is not stored; the receiver chooses a suitable output filename and extension.
- Data is plain and unencrypted. Do not put secrets or credentials in a card.
- The current recovery path corrects supported errors and then verifies the recovered bytes. A separate detect-only mode is not included in 0.1.
- Verification checks recovered data; it does not authenticate the sender.
- Send the original PNG file/attachment. JPEG, screenshots, cropping, resizing, photography, printing, scanning and arbitrary third-party/platform transcoding are outside this acceptance.
- Windows has Copy image; Linux uses Save PNG.
- AI visual interpretation is not a substitute for software Read and byte-exact verification.

## 7. Release gate

Do not mark this candidate accepted or released until:

1. The final source commit has fresh Windows and Linux package artifacts and matching SHA-256 values.
2. The final source commit passes VDCode Prompt regression, Windows Godot UI smoke, Linux desktop package and Windows/Linux interchange audit.
3. Clipboard QA #68 and offline self-check #82 are re-pinned to the final product source and package hashes and rerun.
4. The owner has completed the manual acceptance records above on clean user machines.
5. The owner explicitly approves the release.

**Current status: automated candidate evidence exists; owner-operated clean-machine GUI/DPI acceptance is pending.**
