# Windows-only failure control for two disposable, locally built test directories.
# Holds read-only handles only during each child test. Does not modify package files.
param(
    [Parameter(Mandatory)] [string]$Base,
    [Parameter(Mandatory)] [string]$Candidate,
    [Parameter(Mandatory)] [string]$Python
)
$ErrorActionPreference = "Stop"
if (-not $IsWindows) { throw "PowerShell 7 on Windows required" }
$test = @'
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path
exe, build, locked = sys.argv[1:]
with tempfile.TemporaryDirectory() as d:
    src = Path(d) / 'in.bin'
    out = Path(d) / 'card.png'
    for size in (3314, 3313):
        src.write_bytes(b'a' * size)
        r = subprocess.run([exe, 'encode', '--input', src, '--output', out],
                           cwd=d, capture_output=True, timeout=30)
        if locked != 'none' and (build == 'base' or size == 3313):
            # Only these intentionally broken imports can emit OpenCV's setup hint.
            hint = (b'OpenCV bindings requires "numpy" package.\nInstall it via command:\n'
                    b'    pip install numpy\n') if 'openblas' in locked else b''
            if (r.returncode != 1 or r.stdout.replace(b'\r\n', b'\n') != hint or
                    b'ImportError: DLL load failed' not in r.stderr or out.exists()):
                raise RuntimeError(f"Expected blocked native import, exit={r.returncode}, stderr length={len(r.stderr)}")
            outcome = 'expected ImportError' + (' with numpy hint' if hint else '')
        elif size == 3314:
            if r.returncode != 1 or r.stdout or len(r.stderr.splitlines()) != 1 or out.exists():
                raise RuntimeError("Oversized input must fail without an output")
            if json.loads(r.stderr) != {'status':'failure', 'reason':'payload is 3314 bytes; current M001 source limit is 3313'}:
                raise RuntimeError("Not the expected capacity error")
            outcome = 'one stderr capacity JSON'
        else:
            if r.returncode or r.stderr or len(r.stdout.splitlines()) != 1:
                raise RuntimeError("Valid encode failed after release")
            msg = json.loads(r.stdout)
            if (msg['verified_sha256'] != hashlib.sha256(src.read_bytes()).hexdigest() or
                    msg['output_sha256'] != hashlib.sha256(out.read_bytes()).hexdigest()):
                raise RuntimeError("Digest mismatch")
            outcome = 'verified stdout JSON'
        if list(Path(d).glob('.vdcode-*')):
            raise RuntimeError("Stage leak")
        print(build, locked, size, 'child_exit', r.returncode, outcome)
'@
foreach ($label in @('base', 'candidate')) {
    $folder = if ($label -eq 'base') { $Base } else { $Candidate }
    $exe = (Resolve-Path -LiteralPath (Join-Path $folder 'vdcode-codec.exe')).Path
    foreach ($pattern in @('cv2.pyd', '*openblas*.dll', 'none')) {
        $stream = $null
        try {
            if ($pattern -ne 'none') {
                $lib = @(Get-ChildItem -LiteralPath $folder -Filter $pattern -File -Recurse)
                if ($lib.Count -ne 1) { throw "Expected one $pattern" }
                $stream = [IO.File]::Open($lib[0].FullName, 'Open', 'Read', 'None')
            }
            $test | & $Python -B - $exe $label $pattern
            if ($LASTEXITCODE -ne 0) { throw "Failure control failed for $label and $pattern" }
        } finally {
            if ($stream) { $stream.Dispose() }
        }
    }
}
