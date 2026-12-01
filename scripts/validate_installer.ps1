param(
  [Parameter(Mandatory)][string]$Installer,
  [Parameter(Mandatory)][string]$ExpectedSha,
  [Parameter(Mandatory)][string]$AppId,
  [Parameter(Mandatory)][string]$AppVersion,
  [Parameter(Mandatory)][string]$Revision,
  [Parameter(Mandatory)][string]$SourceDir
)
$ErrorActionPreference = 'Stop'
if (!(Test-Path -LiteralPath $Installer -PathType Leaf)) { throw "Missing installer: $Installer" }
if ($ExpectedSha -notmatch '^[a-fA-F0-9]{64}$' -or $AppId -cne 'GitHubDesktopPortableVhick' -or $AppVersion -notmatch '^\d+\.\d+\.\d+\.\d+$' -or $Revision -notmatch '^r[1-9]\d{0,3}$') { throw 'Invalid official action output identity' }
$ini = Get-Content -LiteralPath (Join-Path $SourceDir 'App/AppInfo/appinfo.ini') -Raw -Encoding utf8
if ($ini -notmatch ('(?im)^AppID=' + [regex]::Escape($AppId) + '\s*$') -or $ini -notmatch ('(?im)^PackageVersion=' + [regex]::Escape($AppVersion) + '\s*$')) { throw 'Official action output identity does not match source metadata' }
$expectedName = "${AppId}_${AppVersion}_official-${Revision}.paf.exe"
if ((Get-Item -LiteralPath $Installer).Name -cne $expectedName) { throw 'Unexpected official installer filename or revision' }
$sha = (Get-FileHash -LiteralPath $Installer -Algorithm SHA256).Hash.ToLowerInvariant()
if ($sha -ne $ExpectedSha.ToLowerInvariant()) { throw "Installer checksum mismatch: $Installer" }
# v1.1.0 emits two independent sidecars; compare both with the action output and actual bytes.
$provenance = Get-Content -LiteralPath "$Installer.json" -Raw -Encoding utf8 | ConvertFrom-Json
if ($provenance.app_id -cne $AppId -or $provenance.folder -cne $AppId -or $provenance.version -cne $AppVersion -or
    $provenance.engine -cne 'official' -or $provenance.provenance -cne 'official-3.9.24-source-compiled-bundled-nsis' -or
    $provenance.sha256 -ine $sha -or $provenance.file -ine (Get-Item -LiteralPath $Installer).FullName) { throw 'Installer provenance mismatch' }
$sidecar = (Get-Content -LiteralPath "$Installer.sha256" -Raw -Encoding ascii).Trim()
if ($sidecar -notmatch ('^' + [regex]::Escape($sha) + '[ \t]+' + [regex]::Escape($expectedName) + '$')) { throw 'Shared installer checksum sidecar mismatch' }
$f = [IO.File]::OpenRead((Resolve-Path -LiteralPath $Installer).Path)
try {
  $r = [IO.BinaryReader]::new($f)
  if ($f.Length -lt 1024 -or $r.ReadUInt16() -ne 0x5A4D) { throw 'Installer is not MZ/PE' }
  $f.Position = 0x3c
  $off = $r.ReadInt32()
  if ($off -lt 64 -or $off + 4 -ge $f.Length) { throw 'Invalid installer PE offset' }
  $f.Position = $off
  if ($r.ReadUInt32() -ne 0x4550) { throw 'Invalid installer PE signature' }
} finally { $f.Dispose() }
$seven = Get-Command 7z.exe -ErrorAction SilentlyContinue | Select-Object -First 1
$sevenPath = if ($seven) { $seven.Source } else { 'C:\Program Files\7-Zip\7z.exe' }
if (!(Test-Path -LiteralPath $sevenPath)) { throw '7-Zip missing: cannot independently validate embedded installer payload' }
& $sevenPath t -bso0 -bsp0 $Installer | Out-Host
if ($LASTEXITCODE -ne 0) { throw '7-Zip archive validation failed' }
$listing = (& $sevenPath l -slt $Installer) -join "`n"
if ($LASTEXITCODE -ne 0) { throw '7-Zip archive listing failed' }
$paths = @($listing -split "`n" | Where-Object { $_ -match '^Path = ' } | ForEach-Object { ($_ -replace '^Path = ', '').Trim().Replace('\','/') })
# NSIS listings may prefix payload paths with $INSTDIR. Match actual entries, not the archive name.
foreach ($required in @('GitHubDesktopPortable.exe','App/AppInfo/appinfo.ini','App/GitHubDesktop/GitHubDesktop.exe','help.html')) {
  $pattern = '(^|/)' + [regex]::Escape($required) + '$'
  if (-not ($paths | Where-Object { $_ -match $pattern })) { throw "Installer missing embedded payload: $required" }
}
if ($paths | Where-Object { $_ -match '^(?:\$INSTDIR/)?Data/.+' }) { throw 'Installer contains unexpected Data payload' }
Write-Host "STATIC-VALIDATED: official installer PE + hash + provenance + 7z archive + app payload: $sha"
