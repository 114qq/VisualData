param(
    [Parameter(Mandatory)][string]$GodotExe,
    [Parameter(Mandatory)][string]$CodecDirectory,
    [Parameter(Mandatory)][string]$OutputDirectory,
    [switch]$Acceptance
)
$ErrorActionPreference = 'Stop'
$godot = (Resolve-Path -LiteralPath $GodotExe).Path
$codec = (Resolve-Path -LiteralPath $CodecDirectory).Path
if (!(Test-Path -LiteralPath (Join-Path $codec 'vdcode-codec.exe') -PathType Leaf)) {
    throw 'Build the Windows one-folder codec before exporting.'
}
$version = (& $godot --version | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $version -notmatch '^4\.6\.3\.stable\.official') {
    throw "Expected official Godot 4.6.3, found $version"
}
$project = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\godot\VDCodePrompt')).Path
$destination = [IO.Path]::GetFullPath($OutputDirectory)
if (Test-Path -LiteralPath $destination) { throw 'OutputDirectory must be new; refusing overwrite.' }
New-Item -ItemType Directory -Path $destination | Out-Null

if ($Acceptance) {
    # Keep QA-only startup scene out of the normal release package.
    $staging = Join-Path (Split-Path -Parent $destination) ('godot-acceptance-source-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $staging | Out-Null
    foreach ($item in @('project.godot', 'export_presets.cfg', 'i18n', 'scripts', 'scenes', 'tests')) {
        Copy-Item -LiteralPath (Join-Path $project $item) -Destination $staging -Recurse
    }
    $acceptanceScene = 'res://tests/exported_codec_acceptance.tscn'
    $projectFile = Join-Path $staging 'project.godot'
    $projectText = Get-Content -LiteralPath $projectFile -Raw
    $startupSetting = [regex] '(?m)^run/main_scene="[^"\r\n]+"'
    if (-not $startupSetting.IsMatch($projectText)) { throw 'Acceptance project has no startup scene setting.' }
    $projectText = $startupSetting.Replace($projectText, ('run/main_scene="' + $acceptanceScene + '"'), 1)
    Set-Content -LiteralPath $projectFile -Value $projectText -Encoding utf8 -NoNewline
    $presetFile = Join-Path $staging 'export_presets.cfg'
    $presetText = Get-Content -LiteralPath $presetFile -Raw
    $exportedScenes = [regex] '(?m)^export_files=PackedStringArray\(([^\r\n)]*)\)'
    if (-not $exportedScenes.IsMatch($presetText)) { throw 'Acceptance export preset has no scene list.' }
    $presetText = $exportedScenes.Replace($presetText, ('export_files=PackedStringArray($1, "' + $acceptanceScene + '")'), 1)
    # The scenes-only export does not follow every transitive GDScript preload.
    $includeFilter = [regex] '(?m)^include_filter="([^"\r\n]*)"'
    if (-not $includeFilter.IsMatch($presetText)) { throw 'Acceptance export preset has no include filter.' }
    $presetText = $includeFilter.Replace($presetText, 'include_filter="$1,tests/desktop_workflow_checks.gd,tests/decode_test_waiter.gd"', 1)
    Set-Content -LiteralPath $presetFile -Value $presetText -Encoding utf8 -NoNewline
    $project = $staging
    Write-Output "Acceptance source retained at $staging"
}
& $godot --headless --path $project --editor --quit
if ($LASTEXITCODE -ne 0) { throw "Godot import failed ($LASTEXITCODE)" }
$exe = Join-Path $destination 'VDCodePrompt.exe'
& $godot --headless --path $project --export-release 'Windows x64 Release' $exe
if ($LASTEXITCODE -ne 0) { throw "Godot export failed ($LASTEXITCODE)" }
foreach ($filename in @('VDCodePrompt.exe', 'VDCodePrompt.pck', 'VDCodePrompt.console.exe')) {
    if (!(Test-Path -LiteralPath (Join-Path $destination $filename) -PathType Leaf)) { throw "Expected export output missing: $filename" }
}
Copy-Item -LiteralPath $codec -Destination (Join-Path $destination 'codec') -Recurse
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'VisualData-QUICKSTART.txt') -Destination $destination
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'samples') -Destination $destination -Recurse
Write-Output "Windows x64 export created at $destination"
