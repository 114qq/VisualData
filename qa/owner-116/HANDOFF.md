# #105 · Owner trial handoff

[Request](https://github.com/114qq/VisualData/issues/105#issuecomment-8217041933) · [start here](OWNER-QUICKSTART.md) · [original sequence](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/ci/preview/ACCEPTANCE.md) · [manifest](manifest.json).

Only the existing #116 ZIP was used. No product build. [Get-FileHash](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/get-filehash) checks its pinned bytes before any extraction. [ExtractToFile](https://learn.microsoft.com/en-us/dotnet/api/system.io.compression.zipfileextensions.extracttofile) reads from the same open stream and refuses overwrites. Use a fresh local directory you control. If interrupted, leave the incomplete copy unused and choose another new path.

- Recorded on Windows 10 19045. The [inline check](logs/snippet.txt) passed on Windows PowerShell 5.1 and PowerShell 7.7. Both [A](logs/A.txt) and [B](logs/B.txt) matched all 1,383 SHA256SUMS entries.
- The [first harness run](logs/first-failure.txt) failed before reaching negative controls. In this environment Python inherited PowerShell 7's module path, hiding Get-FileHash from a nested 5.1 process. The harness restores each child's default module search by omitting the inherited variable. No user environment or script policy edits.
- [Second run](logs/controls.txt) used a non-archive of the expected length, a short file and an existing destination with a sentinel. Rejection exit codes were expected. Using two unchanged extractions, [check.py](check.py) launched a fresh loopback port for each via the exact guide command. It checked the inventory and PCK, terminated just one child and fetched both files from the survivor. It repeated in the opposite order. Times include process creation and two HTTP reads, without a browser. Same-version default launches may reuse a listener, so the explicit port-zero check is essential.

Reproduce on Windows with both shells and Python 3.10+. Start in this directory. Replace placeholders with local paths and do not point to working copies containing unrelated changes.

```powershell
powershell.exe -NoProfile -File .\Verify-Owner.ps1 -Zip $zip -ExtractTo $newA
pwsh.exe -NoProfile -File .\Verify-Owner.ps1 -Zip $zip -ExtractTo $newB
python -B check.py $zip $newA $newB
```

Only automated file and listener checks ran. The owner records their OS, browser, scaling and actual observations locally. All human checks are pending, including interactive shutdown and mobile devices. Do not send personal data. Independent reviewer should check the pins, refusal behavior and launch instructions.
