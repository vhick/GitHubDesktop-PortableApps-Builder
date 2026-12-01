$ErrorActionPreference = 'Stop'
$source = (Resolve-Path -LiteralPath 'work/source').Path
$nodeVersion = (Get-Content -LiteralPath (Join-Path $source '.node-version') -Raw).Trim()
Write-Host "Source Node version: $nodeVersion"
$identityPath = (Resolve-Path 'work/source-identity.json').Path
$identity = Get-Content -LiteralPath $identityPath -Raw | ConvertFrom-Json
function Assert-Lockfiles {
  foreach ($entry in $identity.lockfiles.PSObject.Properties) {
    $path = Join-Path $source $entry.Name
    if (!(Test-Path -LiteralPath $path -PathType Leaf) -or (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ine $entry.Value) {
      throw "Upstream dependency lockfile changed: $($entry.Name)"
    }
  }
}
Assert-Lockfiles
Push-Location $source
try {
  $env:PYTHONUTF8 = '1'
  $env:PYTHONIOENCODING = 'utf-8'
  $env:GHD_PORTABLE_SOURCE_BUILD = '1'
  $env:RELEASE_CHANNEL = 'production'
  # This community source build intentionally uses the PUBLIC upstream development
  # OAuth client from app/app-info.ts. The upstream source selects the
  # x-github-desktop-dev-auth:// callback when DESKTOP_OAUTH_CLIENT_SECRET is absent.
  # Refuse accidental secret injection: it would change the compiled callback and
  # invalidate this launcher's scheme and registry ownership assumptions.
  if ($env:DESKTOP_OAUTH_CLIENT_ID -or $env:DESKTOP_OAUTH_CLIENT_SECRET) {
    throw 'This builder requires upstream public development OAuth credentials. Do not inject DESKTOP_OAUTH_CLIENT_ID/SECRET without a separately audited callback adapter.'
  }
  Write-Host 'OAuth build contract: upstream development client => x-github-desktop-dev-auth (no secret values printed)'

  # BUILD DEPENDENCIES MUST BE PRESENT BEFORE THE UPSTREAM POSTINSTALL HOOK.
  # GitHub Desktop 3.6.10 declares @types/glob under root devDependencies.
  # Yarn Classic silently omits them if NODE_ENV=production during install.
  # The upstream postinstall also runs a nested Yarn install for app/.
  $env:NODE_ENV = 'development'
  $manager = $identity.package_manager
  $env:TARGET_ARCH = 'x64'
  $env:npm_config_arch = 'x64'
  if ($manager -eq 'npm') {
    $npm = (Get-Command npm.cmd -ErrorAction Stop).Source
    $npmVersion = (& $npm --version | Select-Object -Last 1).Trim()
    if ($LASTEXITCODE -ne 0 -or $npmVersion -notmatch '^\d+\.\d+\.\d+$') { throw 'Unable to verify npm version' }
    $minimum = [version]($identity.npm_engine -replace '^>=\s*','')
    if ([version]$npmVersion -lt $minimum) { throw "Bundled npm $npmVersion does not satisfy upstream minimum $minimum" }
    $identity | Add-Member -NotePropertyName package_manager_version -NotePropertyValue $npmVersion -Force
    Write-Host "Installing npm $npmVersion locked dependencies, including devDependencies"
    # Keep lifecycle scripts enabled: upstream postinstall invokes app npm ci,
    # Electron download, native dependencies, and build-script compilation.
    & $npm ci --include=dev --foreground-scripts
    if ($LASTEXITCODE -ne 0) { throw "Upstream npm ci failed: $LASTEXITCODE" }
  } elseif ($manager -eq 'yarn') {
    $vendoredYarn = Get-ChildItem -LiteralPath 'vendor' -Filter 'yarn-*.js' -File | Sort-Object Name | Select-Object -Last 1
    if (!$vendoredYarn) { throw 'Upstream vendored Yarn is missing' }
    $yarnVersion = (& node $vendoredYarn.FullName --version | Select-Object -Last 1).Trim()
    if ($LASTEXITCODE -ne 0) { throw 'Cannot verify vendored Yarn version' }
    $identity | Add-Member -NotePropertyName package_manager_version -NotePropertyValue $yarnVersion -Force
    & node $vendoredYarn.FullName install --frozen-lockfile --non-interactive --production=false
    if ($LASTEXITCODE -ne 0) { throw "Upstream Yarn install failed: $LASTEXITCODE" }
  } else { throw "Unsupported package manager: $manager" }
  $globTypes = Join-Path $source 'node_modules/@types/glob/index.d.ts'
  if (!(Test-Path -LiteralPath $globTypes -PathType Leaf)) {
    throw 'Missing root @types/glob despite full dependency install; refusing to run a broken TypeScript build'
  }
  Assert-Lockfiles
  $env:NODE_ENV = 'production'
  Write-Host 'Compiling source with production build settings...'
  if ($manager -eq 'npm') { & $npm run build:prod }
  else { & node $vendoredYarn.FullName build:prod }
  if ($LASTEXITCODE -ne 0) { throw "Upstream source build failed: $LASTEXITCODE" }
  Assert-Lockfiles
  $identity | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $identityPath -Encoding utf8
  $out = Join-Path $source 'dist/GitHubDesktop-win32-x64'
  if (!(Test-Path -LiteralPath (Join-Path $out 'GitHubDesktop.exe'))) { throw "Missing expected upstream build output: $out" }
  Write-Host "Source build created $out"
} finally { Pop-Location }
