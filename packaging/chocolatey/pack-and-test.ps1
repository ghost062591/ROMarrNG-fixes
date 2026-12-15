param(
    [Parameter(Mandatory)] [string]$Repository,
    [Parameter(Mandatory)] [string]$ReleaseTag,
    [Parameter(Mandatory)] [string]$OutputDirectory
)

$ErrorActionPreference = 'Stop'
if ($Repository -notmatch '^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$' -or
    $ReleaseTag -notmatch '^v\d+\.\d+\.\d+$') {
    throw 'Expected a GitHub repository and a stable vMAJOR.MINOR.PATCH release tag.'
}
$version = $ReleaseTag.Substring(1)
$asset = "ROMarrNG-$version-win-x64.zip"
$release = gh release view $ReleaseTag --repo $Repository --json tagName,isDraft,isPrerelease,assets
if ($LASTEXITCODE -ne 0) { throw "Could not look up $ReleaseTag." }
$release = $release | ConvertFrom-Json
$releaseAssets = @($release.assets | Where-Object { $_.name -ceq $asset -and $_.size -gt 0 })
if ($release.tagName -cne $ReleaseTag -or $release.isDraft -or $release.isPrerelease -or
    $releaseAssets.Count -ne 1) {
    throw "The published release $ReleaseTag does not contain $asset."
}

$sums = gh release download $ReleaseTag --repo $Repository --pattern SHA256SUMS.txt --output -
if ($LASTEXITCODE -ne 0) { throw "Could not download SHA256SUMS.txt for $ReleaseTag." }
$assetPattern = '^(?<hash>[a-fA-F0-9]{64})\s+\*?' + [regex]::Escape($asset) + '\s*$'
$checksums = @($sums | Select-String -Pattern $assetPattern)
if ($checksums.Count -ne 1 -or $checksums[0].Matches[0].Groups['hash'].Value -match '^0{64}$') {
    throw "Expected one real SHA-256 for $asset."
}
$hash = $checksums[0].Matches[0].Groups['hash'].Value.ToLowerInvariant()
if ($releaseAssets[0].digest -and $releaseAssets[0].digest -ne "sha256:$hash") {
    throw "GitHub's asset digest for $asset does not match SHA256SUMS.txt."
}

$stage = Join-Path $OutputDirectory 'stage'
$tools = Join-Path $stage 'tools'
New-Item -ItemType Directory -Path $tools -Force | Out-Null
$stagedSpec = Join-Path $stage 'romarr.nuspec'
$stagedInstaller = Join-Path $tools 'chocolateyinstall.ps1'
[xml]$manifest = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'romarr.nuspec') -Raw
$metadata = $manifest.package.metadata
$templateVersion = $metadata.version
$metadata.version = $version
$metadata.releaseNotes = "https://github.com/$Repository/releases/tag/$ReleaseTag"
$manifest.Save($stagedSpec)

$installer = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'tools/chocolateyinstall.ps1') -Raw
$installer = $installer.Replace("ROMarrNG-$templateVersion-win-x64", "ROMarrNG-$version-win-x64")
$installer = $installer -replace "(?m)^(\s*Url64bit = ')[^']+'", "`${1}https://github.com/$Repository/releases/download/$ReleaseTag/$asset'"
$installer = $installer -replace "(?m)^(\s*Checksum64 = ')[^']+'", "`${1}$hash'"
if (-not $installer.Contains("/releases/download/$ReleaseTag/$asset") -or
    -not $installer.Contains("Checksum64 = '$hash'") -or
    -not $installer.Contains("ROMarrNG-$version-win-x64\ROMarrNG.exe")) {
    throw 'The Chocolatey installer did not render the release URL, checksum and executable path.'
}
Set-Content -LiteralPath $stagedInstaller -Value $installer -Encoding utf8NoBOM

choco pack $stagedSpec --outputdirectory $OutputDirectory
if ($LASTEXITCODE -ne 0) { throw 'Chocolatey failed to pack ROMarrNG.' }
$nupkg = Join-Path $OutputDirectory "romarrng.$version.nupkg"
$zip = [IO.Compression.ZipFile]::OpenRead($nupkg)
try {
    $reader = [IO.StreamReader]::new($zip.GetEntry('romarrng.nuspec').Open())
    try { [xml]$packed = $reader.ReadToEnd() } finally { $reader.Dispose() }
} finally {
    $zip.Dispose()
}
$actual = $packed.package.metadata
if ($actual.id -ne 'romarrng' -or $actual.version -ne $version -or
    $actual.releaseNotes -ne $metadata.releaseNotes -or
    $actual.iconUrl -ne $metadata.iconUrl -or $actual.projectSourceUrl -ne $metadata.projectSourceUrl) {
    throw 'The packed ROMarrNG nuspec lost release metadata.'
}

choco install romarrng --version $version --source $OutputDirectory --yes --no-progress
if ($LASTEXITCODE -ne 0) { throw 'Chocolatey failed to install ROMarrNG.' }
$installed = Join-Path $env:ChocolateyInstall 'lib/romarrng'
$app = Join-Path $installed "tools/ROMarrNG-$version-win-x64/ROMarrNG.exe"
if (-not (Test-Path -LiteralPath $app -PathType Leaf) -or
    -not (Test-Path -LiteralPath "$app.gui" -PathType Leaf)) {
    throw 'The installed package lacks the desktop executable or its GUI marker.'
}
choco uninstall romarrng --yes --no-progress
if ($LASTEXITCODE -ne 0 -or (Test-Path -LiteralPath $app)) {
    throw 'Chocolatey did not remove the installed ROMarrNG executable.'
}
