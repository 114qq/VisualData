# Run only on a disposable local Windows test build. Nothing is renamed or removed.
param(
    [Parameter(Mandatory)] [string]$Folder,
    [Parameter(Mandatory)] [string]$Python
)
$ErrorActionPreference = "Stop"
if (-not $IsWindows) { throw "PowerShell 7 on Windows required" }
$exe = (Resolve-Path -LiteralPath (Join-Path $Folder 'vdcode-codec.exe')).Path
$failed = $false
foreach ($pattern in @('cv2.pyd', '*openblas*.dll', '_imaging.cp*.pyd', 'none')) {
    $stream = $null
    try {
        if ($pattern -ne 'none') {
            $lib = @(Get-ChildItem -LiteralPath $Folder -Filter $pattern -File -Recurse)
            if ($lib.Count -ne 1) { throw "Expected one $pattern" }
            $stream = [IO.File]::Open($lib[0].FullName, 'Open', 'Read', 'None')
        }
        & $Python -B "$PSScriptRoot/check_cli.py" $exe $pattern
        if ($LASTEXITCODE -ne 0) { $failed = $true }
    } finally {
        if ($stream) { $stream.Dispose() }
    }
}
if ($failed) { exit 1 }
