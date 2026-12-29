# Source and artifact inventory method

The following is the read-only analysis used for the saved logs. It is provided as documentation for reviewers, outside the application's build and tests. Run from the repository root with Python 3.10.11, Git and the exact preview Git objects available. Save the first block outside the checkout as `audit100.py` and pass the #93 Windows and #98 Web outer ZIP paths in that order. The script checks source labels and expected digests before reading package contents. It does not execute files from either archive. The Git safe-directory setting is scoped to the current repository for these process-local reads.

```python
"""Read-only, pinned audit for #100. Run outside the working tree with two cached ZIPs."""
import ast
from collections import Counter
from email.parser import BytesParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import subprocess
import sys
from zipfile import ZipFile

MAIN = "71940589dad9eb58b82ce35c24534aff9ed3f761"
WIN = "8ebf2f9bea1e0c403b5a28e7b07dddc55762c37d"
WEB = "446bb9a949608b662f8ea1a8798b6ebacb613f96"
WIN_HASH = "b28393174bfc0c00f66dc29f1d177bc9d748709c971ca1f72829913a14d727ec"
WEB_HASH = "18378591f50fbc113ef5a42a3dc1d75c014c1634703e3ffb1f9a0b0515082cf8"


def git(*args):
    return subprocess.check_output(["git", "-c", "safe.directory=" + Path.cwd().as_posix(), *args])


def read(ref, name):
    return git("show", ref + ":" + name)


def digest(data):
    return sha256(data).hexdigest()


def tree(ref):
    files = git("ls-tree", "-r", "--name-only", ref).decode().splitlines()
    print("SOURCE", ref, "paths", len(files))
    print("Author display names", dict(Counter(git("log", "--format=%an", ref).decode().splitlines())))
    messages = git("log", "--format=%B", ref).decode()
    print("Co-authored-by or Signed-off-by lines",
          len(re.findall(r"^(?:Co-authored-by|Signed-off-by):", messages, re.I | re.M)))
    for name in files:
        if re.search(r"(?i)(^|/)(?:licen[cs]e|notice|copying|copyright|authors|cla|dco|contributing)(?:[.-]|$)", name):
            print(name, digest(read(ref, name)))
        elif re.search(r"(^|/)requirements.*\.txt$", name):
            print(name, *read(ref, name).decode().splitlines())
    if ref != MAIN:
        return
    local = {Path(f).stem for f in files if f.endswith(".py")}
    candidates = {}
    py = [f for f in files if f.endswith(".py")]
    for f in py:
        for node in ast.walk(ast.parse(read(ref, f))):
            if isinstance(node, ast.Import):
                names = [item.name for item in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            else:
                continue
            for module in names:
                key = module.split(".")[0]
                if key and key not in sys.stdlib_module_names and key not in local:
                    candidates.setdefault(key, set()).add(f)
    print("AST", len(py), "Python sources, lexical candidates only")
    for name, hits in sorted(candidates.items()):
        print(name, len(hits), sorted(hits)[0])


def bundle(path, sha, ref):
    data = Path(path).read_bytes()
    if digest(data) != sha:
        raise ValueError("Unexpected outer ZIP")
    with ZipFile(BytesIO(data)) as outer:
        if outer.read("SOURCE_COMMIT.txt").decode().strip() != ref:
            raise ValueError("Unexpected commit")
        print("ZIP", ref, len(data), sha)
        print("outer", sorted(outer.namelist()))
        if ref == WEB:
            return
        expected, name = outer.read("SHA256SUMS").decode().strip().split()
        inner = outer.read(name)
        if digest(inner) != expected:
            raise ValueError("Unexpected inner ZIP")
        print("inner", name, expected)
    with ZipFile(BytesIO(inner)) as z:
        files = sorted(z.namelist())
        print("entries", len(files), "root", sorted({f.split("/")[0] for f in files}))
        for name in files:
            if name.endswith(".dist-info/METADATA"):
                meta = BytesParser().parsebytes(z.read(name))
                print("METADATA", meta["Name"], meta["Version"],
                      meta.get("License-Expression") or meta.get("License")
                      or [c for c in meta.get_all("Classifier", []) if "License" in c])
            if re.search(r"(?i)(licen[cs]e|copying|copyright|notice|\.pck$|\.exe$)", name) or (
                    name.endswith(".dll") and "api-ms-win-" not in name):
                print(digest(z.read(name)), name)
        for name in files:
            if name.endswith("cv2/LICENSE-3RD-PARTY.txt"):
                text = z.read(name).decode(errors="replace")
                print("cv2 FFmpeg notice", "FFmpeg is redistributed" in text)
                print("cv2 LGPL 2.1 text present", "Version 2.1, February 1999" in text)
            if name.endswith("dist-info/licenses/LICENSE.txt") and "numpy-" in name:
                print("NumPy subcomponents", *re.findall(r"^(?:Name|License): (.+)$", z.read(name).decode(), re.M))
            if name.endswith("dist-info/licenses/LICENSE") and "pillow-" in name:
                print("Pillow sections", *re.findall(r"^===== (.*?) =====", z.read(name).decode(), re.M))


for rev in [MAIN, WIN, WEB]:
    tree(rev)
bundle(sys.argv[1], WIN_HASH, WIN)
bundle(sys.argv[2], WEB_HASH, WEB)
```

For the extra Windows checks below, set `$base` and `$websha` to the pinned main and Web commits. Point `$wdir` to the fully extracted Windows package and `$bizqa` to the directory with audit.txt. Use a fresh output directory outside the checkout. In the recorded PowerShell command `gitv` runs Git in the pinned worktree with the worktree path trusted for that invocation.

```powershell
$ci="$wdir/codec/_internal"
$result=& {
 "History of root declarations"
 gitv log --format='%h %s' --follow $base '--' LICENSE
 gitv log --format='%h %s' --follow $base '--' CONTRIBUTING.md
 "Root declaration lines"
 gitv grep -in 'Apache-2.0' $base '--' 'README.md' 'CONTRIBUTING.md'|ForEach-Object {($_ -split ':',2)[1] -replace '^CONTRIBUTING.md:3:.*Contributions','CONTRIBUTING.md:3: ... Contributions'}
 "Pinned project roots, filename and text scan"
 gitv grep -ilE 'copyright |SPDX-License|licensed under|license:|Creative Commons|third-party (licen|notic)' $base '--' ':!LICENSE'
 "Godot and packaging references matching get_license|copyright|license|third.party|NOTICE"
 gitv grep -inE 'get_license|copyright|license|third.party|NOTICE\b' $websha '--' 'godot/VDCodePrompt/**' 'web/**' 'packaging/**'
 if($LASTEXITCODE -gt 1){throw 'text search error'}
 "Runtime files compared to hashes from the verified archive"
 foreach($name in @('python311.dll','libcrypto-3.dll','libssl-3.dll','VCRUNTIME140.dll')){
   $dll=Get-Item -LiteralPath "$ci/$name"
   $sum=(Get-FileHash $dll.FullName).Hash.ToLower()
   if(-not (Select-String -LiteralPath "$bizqa/audit.txt" -SimpleMatch "$sum codec/_internal/$name")){throw "Mismatch"}
   "$name $($dll.VersionInfo.FileVersion) $sum"
 }
 "Godot workflow pins"
 gitv grep -n -F 'version: 4.6.3' $websha '--' '.github/workflows/visualdata-interop.yml' '.github/workflows/visualdata-web.yml'
}
[IO.File]::WriteAllText("$bizqa/details.txt",($result -join [char]10)+[char]10,[Text.UTF8Encoding]::new($false))
Get-Content "$bizqa/details.txt" |ForEach-Object {$_.Substring(0,[Math]::Min(130,$_.Length))}|Select-Object -First 22
```

Document scope and local links were checked separately using the following snippet. The manifest was written before that check and its own hash is excluded to avoid self-reference.

```python
from hashlib import sha256
from pathlib import Path
import re
import subprocess

root=Path("business")
docs=list(root.glob("VDCode-*-v0.1.md"))
assert len(docs)==3
links=0
for doc in sorted(root.glob("*.md")):
    for link in re.findall(r"\]\(([^)]+)\)",doc.read_text(encoding="utf-8")):
        if link.startswith("https://"):
            assert not any(x in link for x in ("?token=", "access_token", "localhost"))
        else:
            path = (doc.parent/link).resolve()
            assert path.is_relative_to(Path.cwd()) and path.is_file(),link
            links+=1
    print(doc.as_posix(),sha256(doc.read_bytes()).hexdigest())
print("PASS",len(docs),"named proposals,",links,"local links")
assert len([p for p in root.rglob("*") if p.suffix in (".gd",".py",".js",".ps1",".exe")])==0
print("PASS documentation and evidence only")

```
