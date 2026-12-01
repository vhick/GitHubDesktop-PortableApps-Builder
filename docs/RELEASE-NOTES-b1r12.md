# b1r12 — consistent default installation folder (2026-12-01)

## Root cause and change

b1r11 stored `AppID=GitHubDesktopPortableVhick` while its ZIP root and launcher were already `GitHubDesktopPortable`. The official engine generates package identity from appinfo.ini, and the official installer appends the AppID to the installation parent. b1r12 uses `APP_ID = FOLDER = GitHubDesktopPortable` (one constant in stage.py), removes the unnecessary staging rename, and aligns the workflow inputs, failure diagnostics, path preflight, installer output identity, filename checks, and metadata validator. The launcher name and unofficial display name/publisher attribution do not change.

Source references: https://github.com/vhick/Portable-Package-Builder/blob/v1.1.0/action.yml and https://github.com/vhick/Portable-Package-Builder/blob/v1.1.0/README.md ; https://portableapps.com/node/24258?page=1 .

## Migration and collision warning

The requested ID is shared by a separate unofficial distribution (https://github.com/daemondevin/GitHubDesktopPortable/blob/master/App/AppInfo/appinfo.ini). Do not install over that package, use both in one PortableApps menu, or assume their profiles are interchangeable. There is no runtime third-party ownership guard in the pinned official installer. Use a dedicated parent folder. Before renaming your own old folder, close all processes, verify clean TraceGuard recovery, back up the entire folder, and ensure the destination does not exist. Preserve Data and never merge two existing installs. Back up personal files in App/Other as the installer may replace those directories. The old release and ZIP remain unchanged. New-identity packaging-only rejects the old metadata intentionally; one full build creates the matching ZIP and PAF.

## Build and expected output

Use full workflow, upstream 3.7.1 or latest, package revision r12, publish true. Expected ZIP `GitHubDesktopPortable_3.7.1_x64_r12.zip`, PAF `GitHubDesktopPortable_3.7.1.12_official-r12.paf.exe`, `SHA256SUMS.txt`. Shared builder v1.1.0 and publisher v1.1.1 remain pinned. No application source, launcher, dependency or heap changes. Short installer paths and ZIP-only fallback retained.

## Evidence

b1r11 installer build is USER-CONFIRMED. b1r12 local static fixtures verify consistent identity, old ID rejection without mutation, same-folder staging and data guard, filename/validation wiring, and preserved short paths. Actual b1r12 Windows build, install destination, interactive runtime and upgrade NOT YET VERIFIED.
