param(
    [Parameter(Mandatory)][string]$ReleaseDirectory,
    [Parameter(Mandatory)][string]$AcceptanceDirectory,
    [Parameter(Mandatory)][string]$LogDirectory
)
$ErrorActionPreference = 'Stop'
$release = (Resolve-Path -LiteralPath $ReleaseDirectory).Path
$qa = (Resolve-Path -LiteralPath $AcceptanceDirectory).Path
$logs = (Resolve-Path -LiteralPath $LogDirectory).Path
$scratch = Join-Path $logs ("desktop-test-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $scratch | Out-Null
foreach ($name in @("VDCodePrompt.exe", "VDCodePrompt.console.exe", "codec/vdcode-codec.exe")) {
    $digest = (Get-FileHash -LiteralPath (Join-Path $release $name)).Hash
    if ($digest -ne (Get-FileHash -LiteralPath (Join-Path $qa $name)).Hash) {
        throw "QA executable differs from the release package ($name)"
    }
    Write-Output "Matched $name SHA256 $digest"
}
if (!(Test-Path -LiteralPath (Join-Path $release 'VisualData-QUICKSTART.txt') -PathType Leaf)) {
    throw 'Missing quick start'
}
# Change only the child test environment. A Windows Python launcher can live in
# the Windows directory itself, so even that path must be excluded.
$saved = @{}
foreach ($key in @('PATH','PYTHONHOME','PYTHONPATH','VDCODE_PYTHON','APPDATA','VDCODE_WORKFLOW_SCREENSHOTS')) {
    $saved[$key] = [Environment]::GetEnvironmentVariable($key)
}
try {
    $env:PATH = Join-Path $env:SystemRoot 'System32'
    $env:PYTHONHOME = $null
    $env:PYTHONPATH = $null
    $env:VDCODE_PYTHON = $null
    $env:VDCODE_WORKFLOW_SCREENSHOTS = $null
    $env:APPDATA = $scratch
    if (Get-Command python.exe,python3.exe,py.exe -ErrorAction SilentlyContinue) {
        throw 'Unexpected system Python or launcher on PATH'
    }
    Write-Output "PATH=$env:PATH. No python.exe, python3.exe or py.exe found. Fresh APPDATA."
    $startup = Join-Path $logs 'windows-clean-startup.log'
    & (Join-Path $release 'VDCodePrompt.console.exe') --headless --quit-after 6 *> $startup
    if ($LASTEXITCODE -ne 0 -or (Select-String -Quiet -Path $startup -Pattern "ERROR:|FAIL:")) {
        throw 'Release startup failed'
    }
    Write-Output "PASS: production PCK started"
    $codec = Join-Path $release 'codec/vdcode-codec.exe'
    $source = Join-Path $release 'samples/binary.bin'
    $generated = Join-Path $scratch 'new card.png'
    & $codec encode --input $source --output $generated
    if ($LASTEXITCODE -ne 0) { throw 'Sample encode failed' }
    foreach ($image in @($generated, (Join-Path $release 'samples/binary.bin.png'))) {
        $output = Join-Path $scratch ([IO.Path]::GetFileName($image) + '.recovered')
        & $codec decode --image $image --output $output
        if ($LASTEXITCODE -ne 0 -or (Get-FileHash -LiteralPath $output).Hash -ne (Get-FileHash -LiteralPath $source).Hash) {
            throw 'Recovered sample differs from source'
        }
        Write-Output "PASS: byte-exact recovery of $([IO.Path]::GetFileName($image))"
    }
    # The QA PCK starts the same UI under a test scene. The shipped PCK has no test entry point.
    $acceptance = Join-Path $logs 'windows-acceptance.log'
    & (Join-Path $qa 'VDCodePrompt.console.exe') --headless --quit-after 8000 *> $acceptance
    $result = $LASTEXITCODE
    Get-Content -LiteralPath $acceptance
    if ($result -ne 0 -or !(Select-String -Quiet -Path $acceptance -SimpleMatch 'Export acceptance failures: 0') -or
        !(Select-String -Quiet -Path $acceptance -SimpleMatch 'Product workflow failures: 0') -or
        (Select-String -Quiet -Path $acceptance -Pattern 'ERROR:|FAIL:')) {
        throw "Exported UI workflow failed ($result)"
    }
} finally {
    foreach ($key in $saved.Keys) {
        [Environment]::SetEnvironmentVariable($key, $saved[$key])
    }
}
