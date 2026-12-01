param([Parameter(Mandatory)][string]$Tag, [string]$Source = 'work/source')
$ErrorActionPreference = 'Stop'
if ($Tag -notmatch '^release-\d+\.\d+\.\d+$') { throw 'Unsafe/nonstable tag' }
if (Test-Path -LiteralPath $Source) { throw "Source path already exists: $Source" }
New-Item -ItemType Directory -Path $Source -Force | Out-Null
& git -C $Source init --quiet
if ($LASTEXITCODE -ne 0) { throw 'git init failed' }
& git -C $Source remote add origin https://github.com/desktop/desktop.git
if ($LASTEXITCODE -ne 0) { throw 'git remote failed' }
& git -C $Source fetch --quiet --depth=1 origin "refs/tags/${Tag}"
if ($LASTEXITCODE -ne 0) { throw 'Git fetch exact stable upstream tag failed' }
& git -C $Source checkout --quiet --detach FETCH_HEAD
if ($LASTEXITCODE -ne 0) { throw 'Git tag checkout failed' }
$commit = (& git -C $Source rev-parse 'HEAD').Trim()
if ($LASTEXITCODE -ne 0 -or $commit -notmatch '^[a-f0-9]{40}$') { throw 'Invalid git commit identity' }
# Match upstream CI's recursive submodule checkout before npm installs local packages.
& git -C $Source submodule update --init --recursive
if ($LASTEXITCODE -ne 0) { throw 'Upstream submodule checkout failed' }
& python "$PSScriptRoot/detect_build_system.py" --source $Source --output work/source-identity.json --tag $Tag --commit $commit
if ($LASTEXITCODE -ne 0) { throw 'Unsupported upstream dependency system or invalid source identity' }
Write-Host "Verified source tag $Tag at commit $commit"
