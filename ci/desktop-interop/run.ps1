param(
    [Parameter(Mandatory)][ValidateSet('produce','consume')][string]$Role,
    [Parameter(Mandatory)][ValidatePattern('^[0-9a-f]{40}$')][string]$Commit
)
# Called as a separate process. Only orchestration can download dependencies.
$ErrorActionPreference = 'Stop'
$bundle = (Resolve-Path -LiteralPath 'bundle').Path
$output = (New-Item -ItemType Directory -Path 'results').FullName
$inputDir = if ($Role -eq 'produce') { $output } else { (Resolve-Path -LiteralPath 'incoming').Path }
if ($IsLinux) {
    docker pull ubuntu:24.04
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    $image = docker image inspect ubuntu:24.04 --format '{{.Id}}'
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    Write-Output "Offline image $image"
    Get-Content -LiteralPath "$PSScriptRoot/offline.sh" -Raw | docker run -i --rm --network none --read-only --cap-drop ALL `
        --security-opt no-new-privileges --user "$(id -u):$(id -g)" `
        --tmpfs /tmp:exec,rw,nosuid,nodev,mode=1777,size=1024m `
        --mount "type=bind,src=$bundle,dst=/bundle,readonly" `
        --mount "type=bind,src=$inputDir,dst=/incoming,readonly" `
        --mount "type=bind,src=$output,dst=/results" `
        $image bash -s -- $Role $Commit
    exit $LASTEXITCODE
}

if (-not $IsWindows) { throw 'Unsupported runner' }
$archive = Join-Path $bundle 'VisualData-0.1-windows-x64.zip'
$hash = (Get-FileHash -LiteralPath $archive).Hash.ToLowerInvariant()
if ($hash -ne (Get-Content -LiteralPath "$archive.sha256" -Raw).Trim()) { throw 'Bad package digest' }
$work = Join-Path ([IO.Path]::GetTempPath()) ('vd-exchange-' + [guid]::NewGuid().ToString("N"))
[IO.Compression.ZipFile]::ExtractToDirectory($archive, $work)
$env:APPDATA = (New-Item -ItemType Directory -Path "$work/profile").FullName
$env:PATH = Join-Path $env:SystemRoot System32
$env:VDCODE_PYTHON = $null
$env:PYTHONPATH = $null
$env:PYTHONHOME = $null
if (Get-Command python.exe,python3.exe,py.exe -ErrorAction SilentlyContinue) { throw 'External Python on PATH' }
Write-Output "Windows System32-only PATH, package SHA256 $hash"
Set-Location -LiteralPath $work
function Invoke-DesktopCheck([string]$Name, [string[]]$Arguments) {
    $log = Join-Path $output "$Name.log"
    & .\VDCodePrompt.console.exe --headless @Arguments *> $log
    $code = $LASTEXITCODE
    Get-Content -LiteralPath $log
    if ($code -ne 0 -or (Select-String -Quiet -Path $log -Pattern 'ERROR:|FAIL:')) {
        throw "Windows $Name failed ($code)"
    }
}
Invoke-DesktopCheck 'startup' @('--quit-after','8')
# Official release builds reject --main-pack. Only the test extraction changes
# names. Mount the original, byte-identical pack after bootstrapping the driver.
Rename-Item -LiteralPath 'VDCodePrompt.pck' -NewName 'Product.pck'
Copy-Item -LiteralPath "$bundle/driver.pck" -Destination 'VDCodePrompt.pck'
Invoke-DesktopCheck 'exchange' @('--quit-after','12000','--',$Role,$inputDir,$output,$Commit,$hash)
if (!(Select-String -Quiet -Path "$output/exchange.log" -SimpleMatch 'Exchange failures: 0')) {
    throw 'Incomplete Windows exchange'
}
if ((Get-Content -Raw -LiteralPath "$output/records.json" | ConvertFrom-Json).pck_sha256 -ne (Get-FileHash -LiteralPath 'Product.pck').Hash) {
    throw 'Product PCK mismatch'
}
'passed' | Set-Content -LiteralPath "$output/completed.txt" -Encoding ascii
