param([Parameter(Mandatory)][string]$OutputDirectory)
$ErrorActionPreference = 'Stop'
$bundle = (Resolve-Path -LiteralPath $OutputDirectory).Path
$version = 'Godot_v4.6.3-stable_win64'
$tools = Join-Path $env:RUNNER_TEMP 'interop-editor'
Invoke-WebRequest -Uri "https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/$version.exe.zip" -OutFile "$tools.zip"
Expand-Archive -LiteralPath "$tools.zip" -DestinationPath $tools
$godot = Join-Path $tools ($version + '_console.exe')
$release = Join-Path $env:RUNNER_TEMP 'interop-windows'
python -m PyInstaller --clean --noconfirm packaging/vdcode-codec.spec
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
./packaging/export-godot-windows.ps1 -GodotExe $godot -CodecDirectory dist/vdcode-codec -OutputDirectory $release
python -B ci/preview/notices.py $godot Windows $release $env:SOURCE_SHA
if ($LASTEXITCODE -ne 0) { throw 'Notice inventory failed' }
$archive = Join-Path $bundle 'VisualData-0.1-windows-x64.zip'
[IO.Compression.ZipFile]::CreateFromDirectory($release, $archive)
(Get-FileHash -LiteralPath $archive).Hash.ToLowerInvariant() | Set-Content -LiteralPath "$archive.sha256" -Encoding ascii
& $godot --headless --path $PSScriptRoot --script res://pack.gd -- "$bundle/driver.pck"
exit $LASTEXITCODE
