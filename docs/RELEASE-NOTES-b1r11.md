# b1r11 — short official installer compilation paths

## Evidence from b1r10
- WINDOWS-COMPILED: GitHub Desktop 3.7.1 (upstream commit 534cde998b8afb4f3b829e1ec6d6dbb27f360f4e), launcher, successful Webpack heap of 10240 MiB.
- STATIC-VALIDATED in Windows CI: ZIP layout, PE headers, metadata, integrity.
- Published ZIP-only release: `portable-ghdesktop-v3.7.1-g534cde99-b31f7ede0-r10-official-ziponly`.
- FAILED/BLOCKED: official 3.9.24 source compiled via MakeNSIS 3.13; file opening error for `App/GitHubDesktop/resources/app/copilot/builtin-skills/customize-cloud-agent/SKILL.md`, line 1798.
- The logged raw path is 262 UTF-16 code units, normalized path 243. Path handling is a strong hypothesis, not a verified runtime diagnosis; the failed isolated copy was not available for inspection.

## Correction
Both workflows allocate an exclusive temporary output directory under RUNNER_TEMP, rather than the deeply nested repository workspace. The pinned v1.1.0 action creates its isolated source at `<output>/_upb_work/official/isolated-source/<AppID>`. The preflight checks file readability, reparse points, and projected raw/normalized path lengths against a conservative 259-unit limit. No application payload is deleted or renamed. On action failure a targeted diagnostic compares presence and SHA-256 of the reported resource in the original and isolated stages. Hosted runner disposal cleans the unique temporary directory. No global long-path policy change. The exact hash and filename in the installer checksum sidecar are required; one or more space/tab separators are accepted.

References:
- https://github.com/vhick/Portable-Package-Builder/blob/v1.1.0/scripts/build-official.ps1
- https://github.com/vhick/Portable-Package-Builder/blob/v1.1.0/scripts/build.ps1
- https://learn.microsoft.com/windows/win32/fileio/maximum-file-path-limitation
- https://sourceforge.net/p/nsis/bugs/1304/

## Retry existing ZIP
Use **Repackage validated GitHub Desktop ZIP (installer only)**:
- source_release_tag: `portable-ghdesktop-v3.7.1-g534cde99-b31f7ede0-r10-official-ziponly`
- source_zip_filename: `GitHubDesktopPortable_3.7.1_x64_r10.zip`
- installer_revision: `r11`
- publish: `true`

ZIP hash recorded in original CI: `ba5cd4dd4dd6d93f937ba806380fa0a46bab4568f5063c1cdd6c808208f3ec5d`. The repackage workflow verifies the publisher checksum, preserves the original ZIP bytes and metadata and generates a separate installer revision. Expected PAF: `GitHubDesktopPortableVhick_3.7.1.10_official-r11.paf.exe`. Expected new release tag: `portable-ghdesktop-v3.7.1-g534cde99-b31f7ede0-r10-official-ziponly-installer-r11-official`. Do not delete the original release. Full builds default to r11, producing their own new ZIP and PAF version.

## Validation
Offline tests cover the exact failing path, short paths, UTF-16 counting, payload readability and data exclusion, long path rejection, and both workflow connections. Windows compiler execution, installer output and actual install/upgrade are not yet verified for b1r11. GitHub Desktop 3.7.1 GUI and sign-in also remain unverified.
