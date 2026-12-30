# Verify only by default. The optional destination must be new and on a local filesystem.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string] $Zip,
    [string] $ExtractTo
)
$ErrorActionPreference = 'Stop'
$expected = '319c86f7696de0c695c8e9de9f388e8793f0b0b135a76b5c2f608b785addae6d'
$index = 'd732b7cef5e9d8b408bb40d77f74682ba5bc441904bd2c3ea3ad329a87b07ab8'
$inputFile = Get-Item -LiteralPath $Zip
if ($inputFile -isnot [IO.FileInfo]) { throw 'Select one local ZIP file.' }
$stream = [IO.File]::Open($inputFile.FullName, 'Open', 'Read', 'Read')
try {
    if ($stream.Length -ne 318342138) { throw 'Wrong ZIP size.' }
    $actual = (Get-FileHash -InputStream $stream -Algorithm SHA256).Hash
    if ($actual -ne $expected) { throw 'Wrong ZIP SHA-256.' }
    Write-Output "Verified #116 ZIP $($stream.Length) bytes SHA256 $actual"
    if (-not $PSBoundParameters.ContainsKey('ExtractTo')) { return }

    Add-Type -AssemblyName System.IO.Compression
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $target = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($ExtractTo)
    if (Test-Path -LiteralPath $target) { throw 'Destination already exists. Use a new folder.' }
    $stream.Position = 0
    $archive = [IO.Compression.ZipArchive]::new($stream, 'Read', $true)
    try {
        $prefix = (New-Item -ItemType Directory -Path $target).FullName + [IO.Path]::DirectorySeparatorChar
        foreach ($entry in $archive.Entries) {
            $path = [IO.Path]::GetFullPath([IO.Path]::Combine($prefix, $entry.FullName))
            if (-not $path.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) {
                throw 'Unexpected path outside extraction root.'
            }
            [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($path))
            [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $path, $false)
        }
    } finally { $archive.Dispose() }
    $list = Join-Path $prefix 'SHA256SUMS'
    if ((Get-FileHash -LiteralPath $list -Algorithm SHA256).Hash -ne $index) { throw 'Wrong file list.' }
    $count = 0
    foreach ($line in [IO.File]::ReadAllLines($list)) {
        $member = Join-Path $prefix $line.Substring(66)
        if ((Get-FileHash -LiteralPath $member -Algorithm SHA256).Hash -ne $line.Substring(0, 64)) {
            throw 'Extracted file mismatch. Do not run this copy.'
        }
        $count++
    }
    if ($count -ne 1383) { throw 'Unexpected inventory length.' }
    Write-Output "Verified $count extracted files. Manual acceptance pending."
} finally { $stream.Dispose() }
