param([Parameter(Mandatory)][string]$Directory)
$ErrorActionPreference = 'Stop'
# Only copies of individually hashed UCRT files go into this temporary directory.
$records = foreach ($entry in (Get-ChildItem -LiteralPath $Directory -File | Sort-Object Name)) {
    $signature = Get-AuthenticodeSignature -LiteralPath $entry.FullName
    [PSCustomObject]@{
        file = $entry.Name
        sha256 = (Get-FileHash -LiteralPath $entry.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
        status = $signature.Status.ToString()
        signer = $signature.SignerCertificate.Subject
        kind = $signature.SignatureType.ToString()
        version = $entry.VersionInfo.FileVersion
    }
}
ConvertTo-Json -InputObject @($records) -Compress
